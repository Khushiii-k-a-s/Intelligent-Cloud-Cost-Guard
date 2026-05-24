from datetime import date

from app.api.schemas import CostPoint, IdleDetectionRequest, InstanceMetrics
from app.services.cost_analysis import build_savings_recommendations, detect_idle_instances
from app.services.forecasting import forecast_costs


def test_forecast_costs_returns_future_points():
    history = [
        CostPoint(date=date(2026, 5, 1), cost=100),
        CostPoint(date=date(2026, 5, 2), cost=110),
        CostPoint(date=date(2026, 5, 3), cost=120),
    ]

    forecast = forecast_costs(history, days_ahead=2)

    assert len(forecast) == 2
    assert forecast[0].date.isoformat() == "2026-05-04"
    assert forecast[1].predicted_cost >= forecast[0].predicted_cost


def test_idle_detection_identifies_idle_resources():
    payload = IdleDetectionRequest(
        instances=[
            InstanceMetrics(
                instance_id="i-idle",
                instance_type="m5.large",
                avg_cpu_utilization=2,
                avg_network_mbps=1,
                hourly_cost_usd=0.1,
                running_hours=48,
            ),
            InstanceMetrics(
                instance_id="i-active",
                instance_type="c5.large",
                avg_cpu_utilization=65,
                avg_network_mbps=12,
                hourly_cost_usd=0.08,
                running_hours=48,
            ),
        ]
    )

    idle = detect_idle_instances(payload)

    assert len(idle) == 1
    assert idle[0].instance_id == "i-idle"


def test_savings_recommendations_combine_idle_and_rightsizing():
    payload = IdleDetectionRequest(
        instances=[
            InstanceMetrics(
                instance_id="i-idle",
                instance_type="m5.large",
                avg_cpu_utilization=2,
                avg_network_mbps=1,
                hourly_cost_usd=0.1,
                running_hours=48,
            ),
            InstanceMetrics(
                instance_id="i-busy",
                instance_type="m5.xlarge",
                avg_cpu_utilization=85,
                avg_network_mbps=25,
                hourly_cost_usd=0.2,
                running_hours=48,
            ),
        ]
    )

    recommendations = build_savings_recommendations(payload)

    assert len(recommendations.recommendations) == 2
    assert recommendations.total_estimated_monthly_savings_usd > 0
