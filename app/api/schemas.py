from datetime import date
from pydantic import BaseModel, Field


class CostPoint(BaseModel):
    date: date
    cost: float = Field(ge=0)


class ForecastRequest(BaseModel):
    history: list[CostPoint] = Field(min_length=2)
    days_ahead: int = Field(default=7, ge=1, le=90)


class ForecastPoint(BaseModel):
    date: date
    predicted_cost: float


class ForecastResponse(BaseModel):
    forecast: list[ForecastPoint]


class InstanceMetrics(BaseModel):
    instance_id: str = Field(min_length=2)
    instance_type: str
    avg_cpu_utilization: float = Field(ge=0, le=100)
    avg_network_mbps: float = Field(ge=0)
    hourly_cost_usd: float = Field(ge=0)
    running_hours: int = Field(ge=0)


class IdleDetectionRequest(BaseModel):
    instances: list[InstanceMetrics]
    cpu_threshold: float = Field(default=10.0, ge=0, le=100)
    network_threshold: float = Field(default=5.0, ge=0)


class IdleInstanceRecommendation(BaseModel):
    instance_id: str
    action: str
    estimated_monthly_savings_usd: float


class IdleDetectionResponse(BaseModel):
    idle_instances: list[IdleInstanceRecommendation]


class SavingsRecommendation(BaseModel):
    title: str
    description: str
    estimated_monthly_savings_usd: float


class RecommendationsResponse(BaseModel):
    recommendations: list[SavingsRecommendation]
    total_estimated_monthly_savings_usd: float
