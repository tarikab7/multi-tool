import asyncio
import pytest
from tools.ffmpeg_helper import run_ffmpeg_with_progress

@pytest.mark.asyncio
async def test_progress():
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", "nullsrc=s=256x256:d=2", "-f", "null", "-"]
    updates = []
    async for update in run_ffmpeg_with_progress(cmd, 2.0):
        updates.append(update)
    assert any(u.get('progress', 0) > 0 for u in updates)

@pytest.mark.asyncio
async def test_cancellation():
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", "nullsrc=s=256x256:d=10", "-f", "null", "-"]
    
    async def run_it():
        async for _ in run_ffmpeg_with_progress(cmd, 10.0):
            pass

    task = asyncio.create_task(run_it())
    await asyncio.sleep(0.5)
    task.cancel()
    
    try:
        await task
    except asyncio.CancelledError:
        pass

    import subprocess
    res = subprocess.run(["pgrep", "ffmpeg"], capture_output=True, text=True)
    assert not res.stdout.strip(), f"Dangling FFmpeg process found:\n{res.stdout}"
