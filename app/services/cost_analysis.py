from app.api.schemas import (
    IdleDetectionRequest,
    IdleInstanceRecommendation,
    RecommendationsResponse,
    SavingsRecommendation,
)

HOURS_PER_MONTH = 730


def detect_idle_instances(payload: IdleDetectionRequest) -> list[IdleInstanceRecommendation]:
    idle = []
    for instance in payload.instances:
        is_low_cpu = instance.avg_cpu_utilization <= payload.cpu_threshold
        is_low_network = instance.avg_network_mbps <= payload.network_threshold
        is_long_running = instance.running_hours >= 24

        if is_low_cpu and is_low_network and is_long_running:
            idle.append(
                IdleInstanceRecommendation(
                    instance_id=instance.instance_id,
                    action="stop_or_schedule",
                    estimated_monthly_savings_usd=round(instance.hourly_cost_usd * HOURS_PER_MONTH, 2),
                )
            )

    return idle


def build_savings_recommendations(payload: IdleDetectionRequest) -> RecommendationsResponse:
    idle = detect_idle_instances(payload)
    recommendations: list[SavingsRecommendation] = []

    for recommendation in idle:
        recommendations.append(
            SavingsRecommendation(
                title=f"Idle EC2 {recommendation.instance_id}",
                description="Instance appears idle. Schedule stop/start windows or terminate if unused.",
                estimated_monthly_savings_usd=recommendation.estimated_monthly_savings_usd,
            )
        )

    for instance in payload.instances:
        if instance.avg_cpu_utilization > 70 and instance.instance_type.startswith("m"):
            savings = round(instance.hourly_cost_usd * 0.2 * HOURS_PER_MONTH, 2)
            recommendations.append(
                SavingsRecommendation(
                    title=f"Rightsize {instance.instance_id}",
                    description="Consider migrating to compute-optimized instances for sustained high CPU workloads.",
                    estimated_monthly_savings_usd=savings,
                )
            )

    total = round(sum(item.estimated_monthly_savings_usd for item in recommendations), 2)
    return RecommendationsResponse(
        recommendations=recommendations,
        total_estimated_monthly_savings_usd=total,
    )
