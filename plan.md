## Objective
Upgrade settings configuration to perform schema validation and add a `/api/settings/verify` endpoint to check if the supplied external API keys (Spotify Client ID/Secret, Last.fm, YouTube API Keys) are formatted correctly.

## Changes Required

### 1. Update `main.py`
- Modify the `Settings` class to include Pydantic `@field_validator` for `spotify_client_id`, `spotify_client_secret`, and `youtube_api_keys`.
  - Spotify keys: Must be 32 hex characters.
  - YouTube keys: Must start with `AIzaSy`.
- Add a new `/api/settings/verify` async endpoint.
  - Test Spotify keys using `/api/token` endpoint (Client Credentials Flow).
  - Test YouTube keys using `/youtube/v3/videos` endpoint.
  - Test Last.fm keys using `/?method=chart.gettoptracks` endpoint.
  - Ensure endpoints are queried using `httpx.AsyncClient` so the main server thread is not blocked.
  - The verification endpoint should return a dictionary of results, indicating `valid`, `invalid`, or `untested` for each key.

### 2. Update `static/index.html`
- There currently doesn't appear to be a UI for settings. We need to add a "Settings" modal or panel where users can view, update, and verify their API keys.
- Add an HTML modal layout with inputs for `spotify_client_id`, `spotify_client_secret`, `youtube_api_keys`, and `last_fm_api_key`.
- Include a "Save Settings" button and a "Verify Keys" button.

### 3. Update `static/app.js`
- Add JavaScript logic to handle opening and closing the settings modal.
- Fetch current settings from `/api/settings` on load and populate the inputs.
- Add event listener to "Save Settings" button to send a POST request to `/api/settings`.
- Add event listener to "Verify Keys" button to send a GET request to `/api/settings/verify` and display the results to the user.

### 4. Create tests
- Create `tests/test_settings.py` to test the Pydantic validation and the `/api/settings/verify` endpoint using `httpx.AsyncClient` and mocked endpoints.

## Test the changes
- Run `PYTHONPATH=. python -m pytest tests/ -v --k "settings"`
