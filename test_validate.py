from pydantic import BaseModel, Field, ValidationError

class Settings(BaseModel):
    spotify_client_id: str = Field(default="", pattern=r"^([a-fA-F0-9]{32})?$")
    spotify_client_secret: str = Field(default="", pattern=r"^([a-fA-F0-9]{32})?$")

print("Testing validation...")
try:
    s = Settings(spotify_client_id="123")
    print("Invalid client_id accepted!")
except ValidationError as e:
    print("Validation error caught (expected for 123):", e)

try:
    s = Settings(spotify_client_secret="abc")
    print("Invalid client_secret accepted!")
except ValidationError as e:
    print("Validation error caught (expected for abc):", e)

print("Tests finished.")
