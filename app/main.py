from fastapi import FastAPI
app = FastAPI(title="Real-Time Anomaly Detection")
@app.get("/health")
def health():
    return {"status":"ok"}
