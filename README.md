# Intelligent Cloud Cost Guard

Production-ready AWS cloud cost monitoring system with ML-based cost forecasting, idle EC2 detection, savings recommendations, and a real-time Streamlit dashboard. Built with FastAPI, PostgreSQL, scikit-learn, and Docker.

## Features
- FastAPI backend with health and analytics endpoints
- PostgreSQL-ready persistence via SQLAlchemy
- scikit-learn forecasting for forward cloud cost projection
- Idle EC2 detection and actionable savings recommendations
- Streamlit dashboard for near real-time operational visibility
- Dockerized deployment with API, dashboard, and PostgreSQL services

## API Endpoints
- `GET /health` - service health
- `POST /forecast` - forecast future costs from historical daily costs
- `POST /idle-ec2` - detect idle EC2 instances from utilization metrics
- `POST /recommendations` - generate savings recommendations and total savings estimate

## Run Locally
```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Run dashboard:
```bash
streamlit run dashboard.py
```

## Run with Docker
```bash
docker compose up --build
```

- API: http://localhost:8000
- Dashboard: http://localhost:8501

## Run Tests
```bash
pytest -q
```
