import pytest
from fastapi.testclient import TestClient
from main import app, Settings, load_config
import uuid

client = TestClient(app)

def test_get_settings(mocker):
    mocker.patch("main.load_config", return_value={"spotify_client_id": "1234567890abcdef1234567890abcdef"})
    response = client.get("/api/settings")
    assert response.status_code == 200
    assert response.json()["spotify_client_id"] == "1234567890abcdef1234567890abcdef"

def test_post_settings(mocker):
    mocker.patch("main.save_config")
    response = client.post("/api/settings", json={
        "spotify_client_id": "1234567890abcdef1234567890abcdef",
        "spotify_client_secret": "1234567890abcdef1234567890abcdef",
        "youtube_api_keys": [],
        "last_fm_api_key": ""
    })
    assert response.status_code == 200
    assert response.json() == {"status": "success"}

def test_run_tool_word_counter(mocker):
    mocker.patch("main.load_config", return_value={})
    response = client.post("/api/run/word_counter", json={
        "text": "Hello world"
    })
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    # Can verify that the task UUID is valid
    assert uuid.UUID(data["task_id"])

def test_run_tool_json_minifier(mocker):
    mocker.patch("main.load_config", return_value={})
    response = client.post("/api/run/json_minifier", json={
        "raw_json": '{"key": "value"}'
    })
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data

def test_run_tool_not_found(mocker):
    response = client.post("/api/run/nonexistent_tool", json={})
    assert response.status_code == 404

def test_run_tool_spotify_downloader(mocker):
    mocker.patch("main.load_config", return_value={})
    
    # Mock network calls to Spotify and Youtube that are done within the tool logic
    # Note: testing tool endpoints in test_api.py usually just triggers task ID creation, 
    # but the API endpoint actually kicks off the task in a BackgroundTask. 
    # Since background tasks are not necessarily fully awaited or may error quickly, mocking protects against network issues.
    mocker.patch("tools.spotify_downloader.fetch_spotify_playlist_tracks", return_value=["Test Track - Test Artist"])
    mocker.patch("tools.spotify_downloader.fetch_youtube_url_yt_dlp", return_value="https://youtube.com/watch?v=test")
    mocker.patch("tools.spotify_downloader.download_track")
    
    response = client.post("/api/run/spotify_downloader", json={
        "playlist_urls": ["https://open.spotify.com/playlist/test"]
    })
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data

def test_run_tool_weather_station(mocker):
    mocker.patch("main.load_config", return_value={})
    
    mocker.patch("tools.weather_station.get_coordinates_sync", return_value={
        "name": "London",
        "country": "UK",
        "latitude": 51.5,
        "longitude": -0.1
    })
    mocker.patch("tools.weather_station.get_weather_forecast_sync", return_value={
        "current_weather": {
            "temperature": 15.0,
            "weathercode": 3,
            "windspeed": 10.0,
            "winddirection": 180
        }
    })
    
    response = client.post("/api/run/weather_station", json={
        "location": "London"
    })
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
