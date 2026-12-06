"""Проверка маршрутов с выполнением lifespan."""

import pytest
from fastapi.testclient import TestClient

from src.api.main import app

VALID = {
    "age": 52,
    "sex": "2",
    "educa": "5",
    "exerany2": "1",
    "physhlth": 4,
    "menthlth": 2,
    "poorhlth": 1,
    "state": "6",
}


def test_health(api_env):
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "model_loaded": True,
        "rows": 60,
        "model_version": "test",
    }


def test_group_stats(api_env):
    with TestClient(app) as client:
        response = client.get("/groups/Отличное/stats")
    assert response.status_code == 200
    assert response.json() == {
        "group": "Отличное",
        "count": 12,
        "median": 26.0,
        "mean": 26.0,
        "missing_share": pytest.approx(1 / 12),
    }


def test_group_unknown(api_env):
    with TestClient(app) as client:
        response = client.get("/groups/неизвестная/stats")
    assert response.status_code == 404


def test_top_limit(api_env):
    with TestClient(app) as client:
        response = client.get("/features/top", params={"limit": 5})
        invalid = client.get("/features/top", params={"limit": 0})
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 5
    assert results == sorted(results, key=lambda row: row["importance"], reverse=True)
    assert invalid.status_code == 422


def test_predict_ok(api_env):
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID)
    assert response.status_code == 200
    prediction = response.json()
    assert isinstance(prediction["prediction"], str)
    assert len(prediction["probabilities"]) == 5
    assert (
        prediction["code"]
        == max(prediction["probabilities"], key=lambda item: item["probability"])[
            "code"
        ]
    )
    assert sum(
        item["probability"] for item in prediction["probabilities"]
    ) == pytest.approx(1)


def test_predict_invalid(api_env):
    with TestClient(app) as client:
        for bad, field in [
            (VALID | {"age": -5}, "age"),
            (VALID | {"physhlth": "абв"}, "physhlth"),
            (VALID | {"extra": True}, "extra"),
        ]:
            response = client.post("/predict", json=bad)
            assert response.status_code == 422
            assert response.json()["detail"][0]["loc"] == ["body", field]


def test_predict_no_model(api_env):
    api_env.unlink()
    with TestClient(app) as client:
        health = client.get("/health")
        response = client.post("/predict", json=VALID)
    assert health.status_code == 200
    assert health.json()["model_loaded"] is False
    assert response.status_code == 503
    assert "README" in response.json()["detail"]
