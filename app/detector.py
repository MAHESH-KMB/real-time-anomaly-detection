from collections import OrderedDict, deque
from threading import RLock
import numpy as np
from sklearn.ensemble import IsolationForest
from app.events import Transaction

class Detector:
    def __init__(self):
        rng = np.random.default_rng(42)
        baseline = rng.lognormal(4, 0.7, 3000)
        self.model = IsolationForest(contamination=0.03, random_state=42, n_jobs=1)
        self.model.fit(np.log1p(baseline).reshape(-1, 1))
        self.history = OrderedDict()
        self.recent = deque(maxlen=500)
        self.lock = RLock()
        self.total = 0
        self.alerts = 0

    def score(self, event: Transaction):
        with self.lock:
            history = self.history.setdefault(event.account_id, deque(maxlen=50))
            self.history.move_to_end(event.account_id)
            if len(self.history) > 10000:
                self.history.popitem(last=False)
            mean = float(np.mean(history)) if history else None
            deviation = float(np.std(history)) if len(history) >= 10 else None
            z = (event.amount - mean) / max(deviation, 1.0) if deviation is not None else None
            features = np.array([[np.log1p(event.amount)]])
            score = float(-self.model.decision_function(features)[0])
            flagged = score > 0 or (z is not None and z > 4)
            result = {**event.model_dump(mode="json"), "anomaly_score":score,
                      "rolling_mean":mean,"z_score":z,"anomaly":bool(flagged),
                      "severity":"high" if flagged and (event.amount > 2000 or (z is not None and z > 6)) else "review" if flagged else "normal"}
            if not flagged:
                history.append(event.amount)
            self.recent.append(result)
            self.total += 1
            self.alerts += int(flagged)
            return result

    def snapshot(self):
        with self.lock:
            return {"total":self.total,"alerts":self.alerts,"events":list(reversed(self.recent))}
