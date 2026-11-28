from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from app.database import get_db
from app.main import app

client = TestClient(app)

def test_health_and_openapi():
    assert client.get('/health').json() == {'status': 'healthy'}
    spec = client.get('/openapi.json').json()
    assert spec['paths']['/tasks']['post']['operationId'] == 'CreateTask'
    assert client.get('/docs').status_code == 200

def test_invalid_inputs():
    for body in ({'title': ' '}, {'title': 'x' * 201}, {'title': 'ok', 'status': 'bad'}):
        assert client.post('/tasks', json=body).status_code == 422
    assert client.get('/tasks/0').status_code == 422
    assert client.get('/tasks?limit=101').status_code == 422

def test_missing_and_db_health():
    db = MagicMock()
    db.get.return_value = None
    app.dependency_overrides[get_db] = lambda: db
    try:
        assert client.get('/tasks/999').status_code == 404
        assert client.get('/health/db').json()['database'] == 'connected'
    finally:
        app.dependency_overrides.clear()
