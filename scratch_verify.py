import asyncio
import httpx

async def verify_keys():
    async with httpx.AsyncClient() as client:
        # Spotify
        # Need to base64 encode client_id:client_secret
        import base64
        # Just an example
        
        pass

if __name__ == '__main__':
    asyncio.run(verify_keys())
