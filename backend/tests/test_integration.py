"""Opt-in SQL Server test; only deletes the row created by this test."""
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.mark.skipif(os.getenv('RUN_DB_INTEGRATION') != '1', reason='Set RUN_DB_INTEGRATION=1 to use configured SQL Server')
def test_sql_server_crud():
    client = TestClient(app)
    assert client.get('/health/db').status_code == 200
    title = 'integration-' + uuid.uuid4().hex
    created = client.post('/tasks', json={'title': title})
    assert created.status_code == 201
    task_id = created.json()['id']
    try:
        assert client.get(f'/tasks/{task_id}').json()['title'] == title
        assert any(t['id'] == task_id for t in client.get('/tasks', params={'search': title}).json()['items'])
        assert client.put(f'/tasks/{task_id}', json={'title': title, 'status': 'in_progress'}).status_code == 200
        assert client.patch(f'/tasks/{task_id}/status', json={'status': 'completed'}).json()['status'] == 'completed'
        assert any(t['id'] == task_id for t in client.get('/tasks', params={'status': 'completed', 'search': title}).json()['items'])
    finally:
        assert client.delete(f'/tasks/{task_id}').status_code == 200
