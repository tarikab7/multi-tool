import pytest
from fastapi.testclient import TestClient
from main import app, Settings, load_config
from httpx import ASGITransport, AsyncClient
import httpx

client = TestClient(app)

def test_get_settings(mocker):
    mocker.patch("main.load_config", return_value={"spotify_client_id": "1234567890abcdef1234567890abcdef"})
    response = client.get("/api/settings")
    assert response.status_code == 200
    data = response.json()
    assert data["spotify_client_id"] == "1234567890abcdef1234567890abcdef"

def test_post_settings(mocker):
    mocker.patch("main.save_config")
    response = client.post("/api/settings", json={
        "spotify_client_id": "1234567890abcdef1234567890abcdef",
        "spotify_client_secret": "1234567890abcdef1234567890abcdef",
        "youtube_api_keys": ["AIzaSyTest123"],
        "last_fm_api_key": "lastfm123"
    })
    assert response.status_code == 200

def test_run_tool_not_found():
    response = client.post("/api/run/non_existent_tool", json={})
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

@pytest.mark.asyncio
async def test_run_tool_success(mocker):
    async def mock_tool_run(params):
        yield {"type": "log", "message": "starting"}
        yield {"type": "success", "message": "done"}

    mock_module = mocker.MagicMock()
    mock_module.run = mock_tool_run
    mocker.patch("importlib.import_module", return_value=mock_module)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/run/dummy_tool", json={"param1": "value1"})
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        task_id = data["task_id"]

        import asyncio
        await asyncio.sleep(0.1)

        cancel_res = await ac.post(f"/api/cancel/{task_id}")
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "already_finished"

@pytest.mark.asyncio
async def test_cancel_running_task(mocker):
    async def mock_tool_run(params):
        import asyncio
        try:
            yield {"type": "log", "message": "starting"}
            await asyncio.sleep(1)
            yield {"type": "success", "message": "done"}
        except asyncio.CancelledError:
            pass

    mock_module = mocker.MagicMock()
    mock_module.run = mock_tool_run
    mocker.patch("importlib.import_module", return_value=mock_module)

    from main import active_tasks
    import asyncio
    task_id = "test-task"
    queue = asyncio.Queue()
    active_tasks[task_id] = {
        "queue": queue,
        "status": "running",
        "task": asyncio.create_task(asyncio.sleep(1))
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        cancel_res = await ac.post(f"/api/cancel/{task_id}")
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "cancelled"

@pytest.mark.asyncio
async def test_cancel_non_existent_task():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        cancel_res = await ac.post("/api/cancel/invalid_task_id")
        assert cancel_res.status_code == 404

@pytest.mark.asyncio
async def test_stream_logs(mocker):
    async def mock_tool_run(params):
        yield {"type": "log", "message": "starting"}
        yield {"type": "success", "message": "done"}

    mock_module = mocker.MagicMock()
    mock_module.run = mock_tool_run
    mocker.patch("importlib.import_module", return_value=mock_module)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/run/dummy_tool", json={"param1": "value1"})
        task_id = response.json()["task_id"]
        
        stream_response = await ac.get(f"/api/stream/{task_id}")
        assert stream_response.status_code == 200

@pytest.mark.asyncio
async def test_stream_logs_non_existent_task():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        stream_response = await ac.get("/api/stream/invalid_task_id")
        assert stream_response.status_code == 404
