from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.detector import Detector
from app.events import Transaction, synthetic_events
from app.main import app

def event(amount):
    return Transaction(event_id="test",account_id="demo",timestamp=datetime.now(timezone.utc),amount=amount)

def test_generator():
    assert len(list(synthetic_events(20))) == 20

def test_detector():
    d = Detector()
    assert d.score(event(8000))["anomaly"]
    assert d.snapshot()["total"] == 1
    assert d.snapshot()["alerts"] == 1

def test_health():
    with TestClient(app) as c:
        assert c.get("/health").status_code == 200
        assert c.post("/predict",json={}).status_code == 422
        assert c.get("/metrics").status_code == 200
