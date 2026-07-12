import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress

async def test():
    # Use dummy.mp4 for testing
    cmd = ["ffmpeg", "-i", "dummy.mp4", "-f", "null", "-"]
    async for update in run_ffmpeg_with_progress(cmd, 2.0):
        print(update)

asyncio.run(test())
