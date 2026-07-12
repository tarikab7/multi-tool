import re
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional

class Settings(BaseModel):
    spotify_client_id: str = ""
    spotify_client_secret: str = ""
    youtube_api_keys: List[str] = []
    last_fm_api_key: str = ""

    @field_validator('spotify_client_id', 'spotify_client_secret')
    @classmethod
    def validate_spotify_key(cls, v):
        if not v:
            return v
        if not re.fullmatch(r'[0-9a-fA-F]{32}', v):
            raise ValueError('Spotify keys must be 32 hex characters')
        return v
        
    @field_validator('youtube_api_keys')
    @classmethod
    def validate_youtube_keys(cls, v):
        for key in v:
            if not key.startswith('AIzaSy'):
                raise ValueError('YouTube keys must start with AIzaSy')
        return v

s = Settings(spotify_client_id="a"*32, youtube_api_keys=["AIzaSyXXXX"])
print(s)
