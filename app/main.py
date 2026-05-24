from datetime import date

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.api.schemas import (
    ForecastRequest,
    ForecastResponse,
    IdleDetectionRequest,
    IdleDetectionResponse,
    RecommendationsResponse,
)
from app.db import Base, engine, get_db
from app.models import DailyCost, SavingsRecord
from app.services.cost_analysis import build_savings_recommendations, detect_idle_instances
from app.services.forecasting import forecast_costs

app = FastAPI(title="Intelligent Cloud Cost Guard", version="1.0.0")

Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/forecast", response_model=ForecastResponse)
def forecast(payload: ForecastRequest, db: Session = Depends(get_db)) -> ForecastResponse:
    for point in payload.history:
        existing = db.query(DailyCost).filter(DailyCost.day == point.date).first()
        if existing:
            existing.cost = point.cost
        else:
            db.add(DailyCost(day=point.date, cost=point.cost))
    db.commit()

    return ForecastResponse(forecast=forecast_costs(payload.history, payload.days_ahead))


@app.post("/idle-ec2", response_model=IdleDetectionResponse)
def idle_ec2(payload: IdleDetectionRequest) -> IdleDetectionResponse:
    return IdleDetectionResponse(idle_instances=detect_idle_instances(payload))


@app.post("/recommendations", response_model=RecommendationsResponse)
def recommendations(payload: IdleDetectionRequest, db: Session = Depends(get_db)) -> RecommendationsResponse:
    result = build_savings_recommendations(payload)
    db.add(
        SavingsRecord(
            day=date.today(),
            estimated_monthly_savings=result.total_estimated_monthly_savings_usd,
        )
    )
    db.commit()
    return result
