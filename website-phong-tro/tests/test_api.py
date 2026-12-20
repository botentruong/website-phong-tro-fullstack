# Smoke tests: chạy sau khi cài dependencies và seed database.
from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health(): assert client.get('/api/health').json()['status']=='ok'
def test_public_rooms(): assert client.get('/api/rooms').status_code==200
def test_areas(): assert client.get('/api/rooms/khu-vuc').status_code==200
