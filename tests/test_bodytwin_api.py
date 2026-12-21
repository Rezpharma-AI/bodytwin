"""bodytwin_api: bp-control uses the serve/artifacts export, hba1c still uses models/.

Calls the endpoint functions directly so CI needs no HTTP test client.
"""
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["BODYTWIN_API_KEY"] = "test-key-123"
from fastapi import HTTPException  # noqa: E402

import bodytwin_api as api  # noqa: E402

OK = {"sbp": 142, "dbp": 88, "sbp_mean_hist": 138, "dbp_mean_hist": 85, "visit_idx": 4,
      "days_since_first": 900, "age": 61, "antihtn_count": 2, "bmi": 29.5, "egfr": None}
SERVE_MANIFEST = json.loads((Path(api.__file__).parent / "serve" / "artifacts"
                             / "manifest.json").read_text())


def status(fn, *args):
    with pytest.raises(HTTPException) as e:
        fn(*args)
    return e.value.status_code


def test_bp_control_uses_new_export_and_keeps_old_fields():
    j = api.bp(api.Request(features=OK))
    assert j["model_version"] == SERVE_MANIFEST["dataset_sha256"][:12]
    assert j["model_sha256"] == SERVE_MANIFEST["models"]["full"]["sha256"]
    assert j["risk"] == j["p_controlled_next_visit"] and 0 <= j["risk"] <= 1
    assert j["synthetic_data_only"] is True and j["imputed_features"] == ["egfr"]


def test_bp_control_validation():
    assert status(api.bp, api.Request(features=dict(OK, sbp=900))) == 422
    assert status(api.bp, api.Request(features={"sbp": 140})) == 422
    j = api.bp(api.Request(model="bp_only", features={"sbp": 120, "dbp": 70}))
    assert j["currently_controlled"] is True


def test_auth():
    assert status(api.auth, "") == 401
    assert status(api.auth, "wrong") == 401
    api.auth("test-key-123")


def test_hba1c_still_served():
    j = api.hba1c(api.Request(features={"hba1c": 7.9}))
    assert 0 <= j["risk"] <= 1


def test_health():
    j = api.health()
    assert j["ok"] and j["models_loaded"] == 6
    assert j["bp_control_dataset_sha256"] == SERVE_MANIFEST["dataset_sha256"][:16]
