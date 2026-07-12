import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress

async def test():
    cmd = ["ffmpeg", "-f", "lavfi", "-i", "testsrc=duration=2:size=1280x720:rate=30", "-f", "null", "-"]
    async for update in run_ffmpeg_with_progress(cmd, 2.0):
        print(update)

asyncio.run(test())
