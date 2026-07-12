import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress

async def test_progress():
    cmd = ["ffmpeg", "-f", "lavfi", "-i", "testsrc=duration=5:size=1280x720:rate=30", "-f", "null", "-"]
    duration = 5.0
    print(f"Testing ffmpeg command: {' '.join(cmd)}")
    print(f"Expected duration: {duration} seconds")
    async for update in run_ffmpeg_with_progress(cmd, duration):
        print(update)

asyncio.run(test_progress())
