# Real-Time Anomaly Detection Engine

[![CI](https://github.com/MAHESH-KMB/real-time-anomaly-detection/actions/workflows/ci.yml/badge.svg)](https://github.com/MAHESH-KMB/real-time-anomaly-detection/actions/workflows/ci.yml)

A streaming ML portfolio project for detecting unusual synthetic financial transactions using Apache Kafka, Isolation Forest, rolling statistics, FastAPI and React.

## Architecture

```mermaid
flowchart LR
    A[Synthetic transaction producer] --> B[Apache Kafka]
    B --> C[Consumer and validation]
    C --> D[Hybrid anomaly detector]
    E[Isolation Forest] --> D
    F[Per-account rolling statistics] --> D
    D --> G[In-memory metrics and alerts]
    G --> H[FastAPI metrics endpoint]
    H --> I[React monitoring dashboard]
    J[Prediction API] --> D
```

## Run locally

Requires Docker with Compose.

```bash
docker compose up --build -d
docker compose exec backend python -m app.stream --count 500 --interval 0.2
```

Open http://localhost:8080. The dashboard refreshes every two seconds and supports alert filtering and pause/resume.

Stop the stack with `docker compose down`.

## Detection approach

- Isolation Forest trained on 3,000 synthetic baseline amounts using log-transformed values.
- Per-account rolling history of up to 50 accepted transactions.
- Positive model anomaly score or rolling z-score above 4 triggers an alert.
- High severity is assigned to flagged amounts above 2,000 or z-scores above 6.
- The producer injects approximately 3% unusually large amounts; these are not confirmed fraud labels.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Process health |
| POST | /predict | Score a transaction |
| GET | /metrics | Counters and recent events |

Example through the local frontend proxy:

```bash
curl -X POST http://localhost:8080/api/predict -H 'Content-Type: application/json' -d '{"event_id":"demo-1","account_id":"demo-01","timestamp":"2026-01-01T12:00:00Z","amount":8000}'
```

## Tests

```bash
pip install -r requirements.txt pytest httpx
python -m pytest -q
cd frontend
npm install
npm run build
```

GitHub Actions runs backend tests and frontend compilation.

## Scope and limitations

This is a local demonstration, not a production fraud system. State is in memory; replay can duplicate metrics. The Kafka broker is single-node and uses plaintext internally. The API has no authentication and should not be publicly exposed. Model accuracy, throughput, live broker integration and container deployment require further evaluation. The health endpoint does not establish broker readiness.

## Technology

Python · scikit-learn · NumPy · Apache Kafka · FastAPI · React · TypeScript · Docker · GitHub Actions
