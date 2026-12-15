from datetime import datetime, timezone
from random import Random
from uuid import uuid4
from pydantic import BaseModel, Field

class Transaction(BaseModel):
    event_id: str = Field(min_length=1,max_length=100)
    account_id: str = Field(min_length=1,max_length=100)
    timestamp: datetime
    amount: float = Field(gt=0,le=1000000,allow_inf_nan=False)

def synthetic_events(count: int, seed: int = 42):
    rng = Random(seed)
    for i in range(count):
        unusual = rng.random() < 0.03
        amount = rng.uniform(2000,8000) if unusual else rng.lognormvariate(4,0.7)
        yield Transaction(event_id=str(uuid4()),account_id=f"demo-{rng.randrange(20):02d}",timestamp=datetime.now(timezone.utc),amount=round(max(0.01,amount),2))
