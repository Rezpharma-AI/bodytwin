"""Contract and safety tests for the bodytwin service. Run: python -m pytest serve\\test_service.py
Needs: pip install pytest httpx. Uses serve/artifacts produced by train_export.py."""
import os
os.environ["BODYTWIN_API_KEY"] = "test-key-123"
from fastapi.testclient import TestClient
import bodytwin_service as svc

OK = {"sbp": 142, "dbp": 88, "sbp_mean_hist": 138, "dbp_mean_hist": 85, "visit_idx": 4,
      "days_since_first": 900, "age": 61, "antihtn_count": 2, "bmi": 29.5, "egfr": None}
H = {"X-API-Key": "test-key-123"}


def client():
    svc.API_KEY = "test-key-123"
    return TestClient(svc.app)  # not a context manager: models load lazily on first use


def post(c, task="bp-control", body=None, headers=H):
    return c.post(f"/v1/predict/{task}", json=body, headers=headers)


def test_health_and_ok_prediction():
    c = client()
    assert c.get("/health").json()["ok"] is True
    r = post(c, body={"features": OK})
    assert r.status_code == 200, r.text
    j = r.json()
    assert 0 <= j["p_controlled_next_visit"] <= 1
    assert j["currently_controlled"] is False and j["imputed_features"] == ["egfr"]
    assert "synthetic" in j["notice"]


def test_bp_only_needs_only_sbp_dbp():
    r = post(client(), body={"model": "bp_only", "features": {"sbp": 120, "dbp": 70}})
    assert r.status_code == 200 and r.json()["currently_controlled"] is True


def test_auth_required():
    c = client()
    assert post(c, body={"features": OK}, headers={}).status_code == 401
    assert post(c, body={"features": OK}, headers={"X-API-Key": "nope"}).status_code == 401


def test_rejections_are_422():
    c = client()
    bad = [dict(OK, sbp=900), dict(OK, extra_field=1), {k: v for k, v in OK.items() if k != "age"},
           dict(OK, controlled=1)]  # controlled contradicts sbp 142
    for feats in bad:
        assert post(c, body={"features": feats}).status_code == 422
    assert post(c, body={"model": "x", "features": OK}).status_code == 422
    raw = ('{"features": {"sbp": NaN, "dbp": 88, "sbp_mean_hist": 138, "dbp_mean_hist": 85, '
           '"visit_idx": 4, "days_since_first": 900, "age": 61, "antihtn_count": 2}}')
    r = c.post("/v1/predict/bp-control", content=raw, headers={**H, "Content-Type": "application/json"})
    assert r.status_code == 422


def test_tasks():
    c = client()
    assert post(c, "hba1c-loss-of-control", {"features": OK}).status_code == 501
    assert post(c, "other", {"features": OK}).status_code == 404
