from datetime import timedelta

import numpy as np
from sklearn.linear_model import LinearRegression

from app.api.schemas import ForecastPoint


def forecast_costs(history, days_ahead: int) -> list[ForecastPoint]:
    ordered = sorted(history, key=lambda point: point.date)
    x = np.arange(len(ordered)).reshape(-1, 1)
    y = np.array([point.cost for point in ordered])

    model = LinearRegression()
    model.fit(x, y)

    start_index = len(ordered)
    x_future = np.arange(start_index, start_index + days_ahead).reshape(-1, 1)
    y_future = model.predict(x_future)

    last_date = ordered[-1].date
    forecast = []
    for idx, prediction in enumerate(y_future, start=1):
        forecast.append(
            ForecastPoint(
                date=last_date + timedelta(days=idx),
                predicted_cost=round(max(float(prediction), 0.0), 2),
            )
        )

    return forecast
