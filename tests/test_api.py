from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get('/health')

    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}


def test_forecast_endpoint():
    payload = {
        'history': [
            {'date': '2026-05-01', 'cost': 100},
            {'date': '2026-05-02', 'cost': 105},
        ],
        'days_ahead': 2,
    }

    response = client.post('/forecast', json=payload)

    assert response.status_code == 200
    body = response.json()
    assert len(body['forecast']) == 2


def test_idle_ec2_endpoint():
    payload = {
        'instances': [
            {
                'instance_id': 'i-idle',
                'instance_type': 'm5.large',
                'avg_cpu_utilization': 3,
                'avg_network_mbps': 1,
                'hourly_cost_usd': 0.1,
                'running_hours': 36,
            }
        ]
    }

    response = client.post('/idle-ec2', json=payload)

    assert response.status_code == 200
    assert len(response.json()['idle_instances']) == 1
