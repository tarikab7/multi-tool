import pytest
import json
import asyncio
from fastapi.testclient import TestClient
from main import app, active_tasks, load_config

client = TestClient(app)

def test_get_settings_api(mocker):
    mocker.patch("main.load_config", return_value={"spotify_client_id": "1234567890abcdef1234567890abcdef", "spotify_client_secret": "abcdef1234567890abcdef1234567890"})
    response = client.get("/api/settings")
    assert response.status_code == 200
    assert response.json()["spotify_client_id"] == "1234567890abcdef1234567890abcdef"

def test_post_settings_api(mocker):
    mocker.patch("main.save_config")
    response = client.post("/api/settings", json={
        "spotify_client_id": "1234567890abcdef1234567890abcdef",
        "spotify_client_secret": "abcdef1234567890abcdef1234567890",
        "youtube_api_keys": [],
        "last_fm_api_key": ""
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_run_tool_not_found():
    response = client.post("/api/run/non_existent_tool", json={})
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_run_tool_success(mocker):
    mocker.patch("main.load_config", return_value={})
    
    # We will mock the importlib.import_module for a tool name "dummy_tool"
    async def dummy_run(params):
        yield {"type": "log", "message": "starting"}
        yield {"type": "success", "message": "done"}
    
    mock_module = mocker.MagicMock()
    mock_module.run = dummy_run
    
    mocker.patch("main.importlib.import_module", return_value=mock_module)
    
    response = client.post("/api/run/dummy_tool", json={"param1": "value1"})
    assert response.status_code == 200
    assert "task_id" in response.json()
    task_id = response.json()["task_id"]
    
    assert task_id in active_tasks

def test_cancel_task(mocker):
    # Setup a dummy task
    task_id = "test_cancel_id"
    active_tasks[task_id] = {
        "queue": asyncio.Queue(),
        "status": "running",
        "task": mocker.MagicMock() # mock asyncio task
    }
    
    response = client.post(f"/api/cancel/{task_id}")
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert active_tasks[task_id]["status"] == "cancelled"
    active_tasks[task_id]["task"].cancel.assert_called_once()
    
    # Clean up
    del active_tasks[task_id]

def test_stream_logs():
    # Setup a dummy task with queue
    task_id = "test_stream_id"
    queue = asyncio.Queue()
    queue.put_nowait({"type": "log", "message": "test message"})
    queue.put_nowait(None) # end of stream
    active_tasks[task_id] = {
        "queue": queue,
        "status": "running",
        "task": None
    }
    
    response = client.get(f"/api/stream/{task_id}")
    assert response.status_code == 200
    
    # Check that events are correctly formatted
    lines = response.text.strip().split("\n\n")
    assert len(lines) >= 1
    assert "event: log" in lines[0]
    assert "test message" in lines[0]
    
    # After stream finishes, if status was finished, it would be deleted.
    # Since we set status=running, it won't be deleted by stream_logs
    if task_id in active_tasks:
        del active_tasks[task_id]
