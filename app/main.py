import os
import logging
from contextlib import asynccontextmanager
from threading import Event, Thread
from fastapi import FastAPI
from app.events import Transaction
from app.detector import Detector
from app.stream import consume

detector = Detector()
log = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    stop = Event()
    thread = None
    if os.getenv("KAFKA_ENABLED", "false").lower() == "true":
        def worker():
            while not stop.is_set():
                try:
                    consume(detector, stop)
                except Exception:
                    log.exception("Kafka consumer failed")
                    stop.wait(3)
        thread = Thread(target=worker, daemon=True)
        thread.start()
    app.state.consumer_thread = thread
    try:
        yield
    finally:
        stop.set()
        if thread:
            thread.join(timeout=5)

app = FastAPI(title="Real-Time Anomaly Detection", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/predict")
def predict(event: Transaction):
    return detector.score(event)

@app.get("/metrics")
def metrics():
    return detector.snapshot()
