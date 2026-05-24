import os
from datetime import date, timedelta

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")


def build_sample_data():
    history_start = date.today() - timedelta(days=6)
    history = [
        {"date": (history_start + timedelta(days=offset)).isoformat(), "cost": 100 + offset * 8}
        for offset in range(7)
    ]
    instances = [
        {
            "instance_id": "i-idle001",
            "instance_type": "m5.large",
            "avg_cpu_utilization": 4,
            "avg_network_mbps": 1,
            "hourly_cost_usd": 0.096,
            "running_hours": 200,
        },
        {
            "instance_id": "i-busy001",
            "instance_type": "m5.xlarge",
            "avg_cpu_utilization": 82,
            "avg_network_mbps": 26,
            "hourly_cost_usd": 0.192,
            "running_hours": 300,
        },
    ]
    return history, instances


st.set_page_config(page_title="Intelligent Cloud Cost Guard", layout="wide")
st.title("Intelligent Cloud Cost Guard Dashboard")

st.caption("Real-time cloud cost insights with forecasting and EC2 optimization recommendations.")

sample_history, sample_instances = build_sample_data()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Cost Forecast")
    if st.button("Refresh Forecast"):
        response = requests.post(f"{API_URL}/forecast", json={"history": sample_history, "days_ahead": 7}, timeout=10)
        response.raise_for_status()
        forecast = response.json()["forecast"]
        forecast_df = pd.DataFrame(forecast)
        st.line_chart(forecast_df.set_index("date")["predicted_cost"])
        st.dataframe(forecast_df, use_container_width=True)

with col2:
    st.subheader("Savings Recommendations")
    if st.button("Refresh Recommendations"):
        response = requests.post(f"{API_URL}/recommendations", json={"instances": sample_instances}, timeout=10)
        response.raise_for_status()
        payload = response.json()
        st.metric("Estimated Monthly Savings (USD)", payload["total_estimated_monthly_savings_usd"])
        st.dataframe(pd.DataFrame(payload["recommendations"]), use_container_width=True)

st.subheader("Idle EC2 Detection")
if st.button("Scan Idle Instances"):
    response = requests.post(f"{API_URL}/idle-ec2", json={"instances": sample_instances}, timeout=10)
    response.raise_for_status()
    idle = response.json()["idle_instances"]
    st.dataframe(pd.DataFrame(idle), use_container_width=True)
