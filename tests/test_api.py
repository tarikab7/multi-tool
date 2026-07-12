import pytest
from fastapi.testclient import TestClient
from main import app, Settings, active_tasks
from pydantic import ValidationError

client = TestClient(app)

def test_get_settings(mocker):
    mocker.patch("main.load_config", return_value={"spotify_client_id": "1234567890abcdef1234567890abcdef"})
    response = client.get("/api/settings")
    assert response.status_code == 200
    assert response.json()["spotify_client_id"] == "1234567890abcdef1234567890abcdef"

def test_post_settings_valid(mocker):
    mocker.patch("main.save_config")
    response = client.post("/api/settings", json={
        "spotify_client_id": "1234567890abcdef1234567890abcdef",
        "spotify_client_secret": "1234567890abcdef1234567890abcdef",
        "youtube_api_keys": ["AIzaSyTestKey"],
        "last_fm_api_key": "lastfm123"
    })
    assert response.status_code == 200
    assert response.json() == {"status": "success"}

@pytest.mark.asyncio
async def test_verify_settings_endpoint(mocker):
    mocker.patch("main.load_config", return_value={
        "spotify_client_id": "1234567890abcdef1234567890abcdef",
        "spotify_client_secret": "1234567890abcdef1234567890abcdef",
        "youtube_api_keys": ["AIzaSyValid", "AIzaSyInvalid"],
        "last_fm_api_key": "lastfm123"
    })

    class MockResponse:
        def __init__(self, status_code, json_data=None):
            self.status_code = status_code
            self._json_data = json_data or {}
        def json(self):
            return self._json_data

    async def mock_post(url, *args, **kwargs):
        if "spotify.com" in str(url):
            return MockResponse(200)
        return MockResponse(404)

    async def mock_get(url, *args, **kwargs):
        if "youtube" in str(url):
            if "AIzaSyValid" in str(url):
                return MockResponse(200)
            else:
                return MockResponse(401)
        if "audioscrobbler" in str(url):
            return MockResponse(200, {"results": {}})
        return MockResponse(404)

    mock_client_instance = mocker.MagicMock()
    mock_client_instance.post = mocker.AsyncMock(side_effect=mock_post)
    mock_client_instance.get = mocker.AsyncMock(side_effect=mock_get)
    mock_client_instance.__aenter__.return_value = mock_client_instance

    mocker.patch("main.httpx.AsyncClient", return_value=mock_client_instance)

    response = client.get("/api/settings/verify")
    assert response.status_code == 200
    data = response.json()
    assert data["spotify"] == "valid"
    assert data["youtube"] == ["valid", "invalid"]
    assert data["lastfm"] == "valid"

def test_run_tool(mocker):
    mocker.patch("main.load_config", return_value={})
    response = client.post("/api/run/word_counter", json={"text": "Hello world"})
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    task_id = data["task_id"]
    assert task_id in active_tasks

def test_run_tool_not_found(mocker):
    mocker.patch("main.load_config", return_value={})
    response = client.post("/api/run/non_existent_tool", json={})
    assert response.status_code == 404

def test_cancel_task(mocker):
    mocker.patch("main.load_config", return_value={})
    response = client.post("/api/run/word_counter", json={"text": "Hello world"})
    task_id = response.json()["task_id"]
    
    # We might have already finished it, we mock the task to be running
    if task_id in active_tasks:
        active_tasks[task_id]["status"] = "running"
        active_tasks[task_id]["task"] = mocker.MagicMock()
        
    response = client.post(f"/api/cancel/{task_id}")
    assert response.status_code == 200
    assert response.json()["status"] in ["cancelled", "already_finished"]

def test_cancel_task_not_found():
    response = client.post("/api/cancel/invalid_task_id")
    assert response.status_code == 404
