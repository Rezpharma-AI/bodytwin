"""Private bodytwin research service for RezpharmaAI.

Contract (matches RezpharmaAI api_server._bodytwin_call):
    POST /v1/predict/{task}      header X-API-Key, body {"model": optional, "features": {...}}
    GET  /health
Tasks: "bp-control" (implemented), "hba1c-loss-of-control" (not available: 501).
Env: BODYTWIN_API_KEY (required), BODYTWIN_ARTIFACTS (default serve/artifacts).

Research only. Models were trained and validated on synthetic Synthea data. The service
accepts numeric features only (no identifiers), never logs request bodies, and returns a
probability with context, never a clinical recommendation.
"""
import hashlib
import hmac
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, Optional

import joblib
import numpy as np
import sklearn
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

ART = Path(os.getenv("BODYTWIN_ARTIFACTS", "serve/artifacts"))
API_KEY = os.getenv("BODYTWIN_API_KEY", "").strip()
NOTICE = "Research output from a model validated on synthetic data only. Not for clinical use."

# (min, max) plausibility ranges; values outside are rejected with 422.
RANGES = {
    "sbp": (50, 300), "dbp": (30, 200), "controlled": (0, 1), "visit_idx": (0, 1000),
    "sbp_mean_hist": (50, 300), "dbp_mean_hist": (30, 200), "days_since_first": (0, 40000),
    "age": (0, 120), "bmi": (10, 80), "egfr": (1, 200), "antihtn_count": (0, 100),
}
REQUIRED_BP_ONLY = ["sbp", "dbp"]
REQUIRED_FULL = ["sbp", "dbp", "sbp_mean_hist", "dbp_mean_hist", "visit_idx",
                 "days_since_first", "age", "antihtn_count"]
OPTIONAL_FULL = ["bmi", "egfr"]  # missing values are median-imputed, as in training

_STATE: Dict[str, object] = {}


@asynccontextmanager
async def lifespan(_app):
    if not API_KEY:
        raise RuntimeError("BODYTWIN_API_KEY is not set")
    _load()
    yield


app = FastAPI(title="Bodytwin research service", version="1.0.0", lifespan=lifespan,
              docs_url=None, redoc_url=None, openapi_url=None)


class Req(BaseModel):
    model: Optional[str] = None
    features: Dict[str, Optional[float]] = Field(max_length=20)


def _load():
    if _STATE:
        return _STATE
    man = json.loads((ART / "manifest.json").read_text(encoding="utf-8"))
    if man["sklearn_version"] != sklearn.__version__:
        raise RuntimeError(f"scikit-learn {sklearn.__version__} installed, models were "
                           f"trained with {man['sklearn_version']}; install that version")
    models = {}
    for name, info in man["models"].items():
        p = ART / info["file"]
        if hashlib.sha256(p.read_bytes()).hexdigest() != info["sha256"]:
            raise RuntimeError(f"model file hash mismatch: {name}")
        models[name] = joblib.load(p)
    _STATE.update(manifest=man, models=models)
    return _STATE


def _check_key(key: Optional[str]):
    if not key or not hmac.compare_digest(key.encode(), API_KEY.encode()):
        raise HTTPException(401, "invalid API key")


@app.get("/health")
def health():
    m = _load()["manifest"]
    return {"ok": True, "task": m["task"], "dataset_sha256": m["dataset_sha256"][:16]}


@app.post("/v1/predict/{task}")
def predict(task: str, req: Req, x_api_key: Optional[str] = Header(default=None)):
    _check_key(x_api_key)
    if task == "hba1c-loss-of-control":
        raise HTTPException(501, "task not available")
    if task != "bp-control":
        raise HTTPException(404, "unknown task")
    return predict_bp_control(req)


def predict_bp_control(req: Req) -> dict:
    """Validate features and score bp-control. Callers must authenticate first."""
    task = "bp-control"
    st = _load()
    name = req.model or "full"
    if name not in st["models"]:
        raise HTTPException(422, "unknown model")
    info = st["manifest"]["models"][name]
    cols = info["features"]
    f = dict(req.features)
    unknown = [k for k in f if k not in RANGES]
    if unknown:
        raise HTTPException(422, "unknown feature")
    required = REQUIRED_BP_ONLY if name == "bp_only" else REQUIRED_FULL
    if any(f.get(k) is None for k in required):
        raise HTTPException(422, "missing required feature")
    for k, v in f.items():
        if v is None:
            continue
        lo, hi = RANGES[k]
        if not (np.isfinite(v) and lo <= v <= hi):
            raise HTTPException(422, "feature out of range")
    controlled_now = bool(f["sbp"] < 130 and f["dbp"] < 80)
    if f.get("controlled") is not None and bool(f["controlled"]) != controlled_now:
        raise HTTPException(422, "controlled does not match sbp and dbp")
    f["controlled"] = float(controlled_now)
    imputed = [c for c in cols if f.get(c) is None]
    x = np.array([[np.nan if f.get(c) is None else float(f[c]) for c in cols]])
    p = float(st["models"][name].predict_proba(x)[0, 1])
    ref = st["manifest"]["persistence_reference"]
    return {
        "task": task,
        "model": name,
        "p_controlled_next_visit": round(p, 4),
        "currently_controlled": controlled_now,
        "persistence_reference": round(
            ref["p_controlled_next_if_controlled" if controlled_now
                else "p_controlled_next_if_uncontrolled"], 4),
        "imputed_features": imputed,
        "model_version": st["manifest"]["dataset_sha256"][:12],
        "notice": NOTICE,
    }
