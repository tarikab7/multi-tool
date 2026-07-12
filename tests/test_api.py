import pytest
from fastapi.testclient import TestClient
from main import app
import json
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock
import time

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

def test_run_tool_success(mocker):
    # Mocking the load_config
    mocker.patch("main.load_config", return_value={})
    
    response = client.post("/api/run/word_counter", json={
        "text": "hello world"
    })
    assert response.status_code == 200
    assert "task_id" in response.json()

def test_run_tool_not_found():
    response = client.post("/api/run/nonexistent_tool", json={})
    assert response.status_code == 404

def test_cancel_task(mocker):
    mocker.patch("main.load_config", return_value={})
    
    # Run tool to get task_id
    run_response = client.post("/api/run/word_counter", json={
        "text": "hello world"
    })
    task_id = run_response.json()["task_id"]
    
    cancel_response = client.post(f"/api/cancel/{task_id}")
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] in ["cancelled", "already_finished"]

def test_cancel_task_not_found():
    cancel_response = client.post("/api/cancel/invalid_id")
    assert cancel_response.status_code == 404

def test_stream_task_not_found():
    response = client.get("/api/stream/invalid_id")
    assert response.status_code == 404

def test_stream_task_logs(mocker):
    mocker.patch("main.load_config", return_value={})
    
    # Mock the run_word_counter to return faster so that we can grab success before cancel
    import tools.word_counter
    async def mock_word_counter_run(params):
        yield {"type": "log", "message": "Started"}
        yield {"type": "success", "message": "Finished"}
        
    mocker.patch("tools.word_counter.run", side_effect=mock_word_counter_run)

    run_response = client.post("/api/run/word_counter", json={
        "text": "hello"
    })
    task_id = run_response.json()["task_id"]
    
    # Give some time for background task
    time.sleep(0.5)

    response = client.get(f"/api/stream/{task_id}")
    assert response.status_code == 200
    assert "event: log" in response.text
    assert "event: success" in response.text
