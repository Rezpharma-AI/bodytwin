"""bodytwin_api: bp-control uses the serve/artifacts export, hba1c still uses models/."""
import json
import os
from pathlib import Path

os.environ["BODYTWIN_API_KEY"] = "test-key-123"
from fastapi.testclient import TestClient  # noqa: E402

import bodytwin_api  # noqa: E402

H = {"X-API-Key": "test-key-123"}
OK = {"sbp": 142, "dbp": 88, "sbp_mean_hist": 138, "dbp_mean_hist": 85, "visit_idx": 4,
      "days_since_first": 900, "age": 61, "antihtn_count": 2, "bmi": 29.5, "egfr": None}
SERVE_MANIFEST = json.loads((Path(bodytwin_api.__file__).parent / "serve" / "artifacts"
                             / "manifest.json").read_text())
c = TestClient(bodytwin_api.app)


def test_bp_control_uses_new_export_and_keeps_old_fields():
    r = c.post("/v1/predict/bp-control", json={"features": OK}, headers=H)
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["model_version"] == SERVE_MANIFEST["dataset_sha256"][:12]
    assert j["model_sha256"] == SERVE_MANIFEST["models"]["full"]["sha256"]
    assert j["risk"] == j["p_controlled_next_visit"] and 0 <= j["risk"] <= 1
    assert j["synthetic_data_only"] is True and j["imputed_features"] == ["egfr"]


def test_bp_control_validation_and_auth():
    assert c.post("/v1/predict/bp-control", json={"features": OK}).status_code == 401
    bad = dict(OK, sbp=900)
    assert c.post("/v1/predict/bp-control", json={"features": bad}, headers=H).status_code == 422
    r = c.post("/v1/predict/bp-control", json={"model": "bp_only",
               "features": {"sbp": 120, "dbp": 70}}, headers=H)
    assert r.status_code == 200 and r.json()["currently_controlled"] is True


def test_hba1c_still_served():
    r = c.post("/v1/predict/hba1c-loss-of-control", json={"features": {"hba1c": 7.9}}, headers=H)
    assert r.status_code == 200 and 0 <= r.json()["risk"] <= 1


def test_health():
    j = c.get("/health").json()
    assert j["ok"] and j["models_loaded"] == 6
    assert j["bp_control_dataset_sha256"] == SERVE_MANIFEST["dataset_sha256"][:16]
