from fastapi import FastAPI
from app.events import Transaction
from app.detector import Detector

app = FastAPI(title="Real-Time Anomaly Detection")
detector = Detector()

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/predict")
def predict(event: Transaction):
    return detector.score(event)

@app.get("/metrics")
def metrics():
    return detector.snapshot()
