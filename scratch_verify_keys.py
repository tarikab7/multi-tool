import asyncio
import httpx
import base64

async def verify():
    settings = {
        "spotify_client_id": "test_id",
        "spotify_client_secret": "test_secret",
        "youtube_api_keys": ["AIzaSytest"],
        "last_fm_api_key": "test_last_fm"
    }
    
    results = {
        "spotify": "untested",
        "youtube": "untested",
        "last_fm": "untested"
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        # Spotify Check
        if settings.get("spotify_client_id") and settings.get("spotify_client_secret"):
            try:
                auth_str = f"{settings['spotify_client_id']}:{settings['spotify_client_secret']}"
                b64_auth = base64.b64encode(auth_str.encode()).decode()
                response = await client.post(
                    "https://accounts.spotify.com/api/token",
                    headers={"Authorization": f"Basic {b64_auth}"},
                    data={"grant_type": "client_credentials"}
                )
                if response.status_code == 200:
                    results["spotify"] = "valid"
                elif response.status_code in (400, 401):
                    results["spotify"] = "invalid"
                else:
                    results["spotify"] = f"error_{response.status_code}"
            except Exception as e:
                results["spotify"] = f"error_{str(e)}"
        
        # YouTube Check
        youtube_keys = settings.get("youtube_api_keys", [])
        if youtube_keys:
            # Check the first key
            key = youtube_keys[0]
            try:
                response = await client.get(
                    "https://www.googleapis.com/youtube/v3/videos",
                    params={"part": "id", "chart": "mostPopular", "key": key, "maxResults": 1}
                )
                if response.status_code == 200:
                    results["youtube"] = "valid"
                elif response.status_code in (400, 403):
                    results["youtube"] = "invalid"
                else:
                    results["youtube"] = f"error_{response.status_code}"
            except Exception as e:
                results["youtube"] = f"error_{str(e)}"
                
        # Last.fm Check
        last_fm_key = settings.get("last_fm_api_key")
        if last_fm_key:
            try:
                response = await client.get(
                    "http://ws.audioscrobbler.com/2.0/",
                    params={"method": "chart.gettoptracks", "api_key": last_fm_key, "format": "json", "limit": 1}
                )
                if response.status_code == 200:
                    data = response.json()
                    if "error" in data:
                        results["last_fm"] = "invalid"
                    else:
                        results["last_fm"] = "valid"
                elif response.status_code in (400, 403):
                    results["last_fm"] = "invalid"
                else:
                    results["last_fm"] = f"error_{response.status_code}"
            except Exception as e:
                results["last_fm"] = f"error_{str(e)}"
                
    print(results)

asyncio.run(verify())
