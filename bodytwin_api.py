"""Read-only prediction API for the CDSS. Private network only; no public domain.

Run: uvicorn bodytwin_api:app --host :: --port $PORT
Auth: header X-API-Key must equal env BODYTWIN_API_KEY (fails closed if unset).
Models are verified against models/manifest.json sha256 before loading.
SYNTHETIC-DATA VALIDATION ONLY, NOT FOR CLINICAL USE.
"""
import hashlib
import hmac
import json
import os
import sys
from pathlib import Path

import joblib
import numpy as np
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

MODEL_DIR = Path(__file__).parent / "models"

# bp-control is served by the validated Run B export in serve/artifacts (95,148 rows,
# dataset sha 05c9e98a...). hba1c-loss-of-control still uses models/ until it is re-exported.
SERVE_DIR = Path(__file__).parent / "serve"
os.environ.setdefault("BODYTWIN_ARTIFACTS", str(SERVE_DIR / "artifacts"))
sys.path.insert(0, str(SERVE_DIR))
import bodytwin_service as _bp  # noqa: E402

DISCLAIMER = "synthetic-data validation only, not for clinical use"

app = FastAPI(title="bodytwin", docs_url=None, redoc_url=None, openapi_url=None)
_manifest: dict = {}
_models: dict = {}


def _load() -> None:
    mf = MODEL_DIR / "manifest.json"
    if not mf.exists():
        return
    _manifest.update(json.loads(mf.read_text()))
    for task, t in _manifest["tasks"].items():
        for name, m in t["models"].items():
            p = MODEL_DIR / m["file"]
            if hashlib.sha256(p.read_bytes()).hexdigest() != m["sha256"]:
                raise RuntimeError(f"hash mismatch for {p.name}")
            _models[(task, name)] = joblib.load(p)


_load()
_bp._load()  # fail at startup on a missing model, hash mismatch or wrong scikit-learn


def auth(x_api_key: str = Header(default="")) -> None:
    key = os.environ.get("BODYTWIN_API_KEY", "")
    if not key or not hmac.compare_digest(x_api_key.encode(), key.encode()):
        raise HTTPException(401, "unauthorized")


class Request(BaseModel):
    model: str | None = Field(None, description="model name; default is the task's primary")
    features: dict[str, float | None]


def _predict(task: str, req: Request) -> dict:
    if task not in _manifest.get("tasks", {}):
        raise HTTPException(503, "models not loaded")
    t = _manifest["tasks"][task]
    name = req.model or t["primary"]
    if name not in t["models"]:
        raise HTTPException(422, f"unknown model; choose from {sorted(t['models'])}")
    cols = t["models"][name]["features"]
    unknown = set(req.features) - set(cols)
    if unknown:
        raise HTTPException(422, f"unknown features: {sorted(unknown)}")
    row = np.array([[np.nan if req.features.get(c) is None else req.features[c] for c in cols]], float)
    if np.isnan(row).all():
        raise HTTPException(422, f"provide at least one of {cols}")
    risk = float(_models[(task, name)].predict_proba(row)[0, 1])
    return {"risk": risk, "model": name, "model_version": t.get("version", _manifest["version"]),
            "model_sha256": t["models"][name]["sha256"],
            "synthetic_data_only": True, "disclaimer": DISCLAIMER}


@app.get("/health")
def health() -> dict:
    return {"ok": True, "models_loaded": len(_models) + len(_bp._load()["models"]),
            "bp_control_dataset_sha256": _bp._load()["manifest"]["dataset_sha256"][:16]}


@app.post("/v1/predict/hba1c-loss-of-control", dependencies=[Depends(auth)])
def hba1c(req: Request) -> dict:
    return _predict("hba1c-loss-of-control", req)


@app.post("/v1/predict/bp-control", dependencies=[Depends(auth)])
def bp(req: Request) -> dict:
    out = _bp.predict_bp_control(_bp.Req(model=req.model, features=req.features))
    man = _bp._load()["manifest"]
    # Keep the previous response fields so existing callers keep working.
    out.update(risk=out["p_controlled_next_visit"],
               model_sha256=man["models"][out["model"]]["sha256"],
               synthetic_data_only=True, disclaimer=DISCLAIMER)
    return out


@app.get("/_stcore/health")
def health_alias() -> dict:
    """Same path the Streamlit service uses, so one railway.json healthcheck fits both."""
    return {"ok": True}
