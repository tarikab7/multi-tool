import pytest
import asyncio
import json
from fastapi.testclient import TestClient
from main import app, active_tasks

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

@pytest.fixture(autouse=True)
def cleanup_active_tasks():
    # Clear the active tasks before and after each test
    active_tasks.clear()
    yield
    active_tasks.clear()

def test_run_tool(mocker):
    # Mock importlib and getattr
    mock_module = mocker.MagicMock()
    async def dummy_generator(params):
        # Add sleep to keep it running
        await asyncio.sleep(0.5)
        yield {"type": "log", "message": "Dummy start"}
        yield {"type": "success", "message": "Dummy end"}
    
    mocker.patch("main.importlib.import_module", return_value=mock_module)
    mocker.patch("builtins.getattr", return_value=dummy_generator)

    response = client.post("/api/run/dummy_tool", json={"dummy_param": "value"})
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    
    task_id = data["task_id"]
    assert task_id in active_tasks
    assert active_tasks[task_id]["status"] in ["running", "finished"]

import httpx

@pytest.mark.asyncio
async def test_cancel_task():
    # Since we can't share the asyncio event loop easily with TestClient when
    # manipulating global state, we use AsyncClient to hit the application directly.
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as async_client:
        task_id = "test_cancel_id"
        dummy_task = asyncio.create_task(asyncio.sleep(10))
        active_tasks[task_id] = {
            "queue": asyncio.Queue(),
            "status": "running",
            "task": dummy_task
        }
        
        response = await async_client.post(f"/api/cancel/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"
        assert active_tasks[task_id]["status"] == "cancelled"
        
        await asyncio.sleep(0.1)
        assert dummy_task.cancelled()

@pytest.mark.asyncio
async def test_stream_logs():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as async_client:
        task_id = "test_stream_id"
        queue = asyncio.Queue()
        
        active_tasks[task_id] = {
            "queue": queue,
            "status": "finished",
            "task": None
        }
        
        await queue.put({"type": "log", "message": "test msg"})
        await queue.put(None)
        
        async with async_client.stream("GET", f"/api/stream/{task_id}") as response:
            assert response.status_code == 200
            content = await response.aread()
            content = content.decode()
            
        expected_event = 'event: log\ndata: {"type": "log", "message": "test msg"}\n\n'
        assert expected_event in content
        
        assert task_id not in active_tasks
