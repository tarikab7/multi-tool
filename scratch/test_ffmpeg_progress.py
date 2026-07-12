import asyncio
import os
import sys

from tools.audio_trimmer import run as run_audio_trimmer
from tools.video_to_audio import run as run_video_to_audio
from tools.video_stabilizer import run as run_video_stabilizer

async def test_audio_trimmer():
    print("Testing audio_trimmer...")
    params = {
        "audio_path": "dummy.mp3",
        "start_time": "00:00:01",
        "end_time": "00:00:02",
        "output_path": "dummy_trimmed.mp3"
    }
    progress_count = 0
    async for event in run_audio_trimmer(params):
        print(event)
        if event.get("type") == "progress":
            progress_count += 1
    assert progress_count > 0, "No progress events received for audio_trimmer"
    if os.path.exists("dummy_trimmed.mp3"):
        os.remove("dummy_trimmed.mp3")

async def test_video_to_audio():
    print("\nTesting video_to_audio...")
    params = {
        "video_path": "dummy.mp4",
        "format_type": "mp3",
        "output_path": "dummy_audio.mp3"
    }
    progress_count = 0
    async for event in run_video_to_audio(params):
        print(event)
        if event.get("type") == "progress":
            progress_count += 1
    assert progress_count > 0, "No progress events received for video_to_audio"
    if os.path.exists("dummy_audio.mp3"):
        os.remove("dummy_audio.mp3")

async def test_video_stabilizer():
    print("\nTesting video_stabilizer...")
    params = {
        "video_path": "dummy.mp4",
        "output_path": "dummy_stabilized.mp4"
    }
    progress_count = 0
    async for event in run_video_stabilizer(params):
        print(event)
        if event.get("type") == "progress":
            progress_count += 1
    assert progress_count > 0, "No progress events received for video_stabilizer"
    if os.path.exists("dummy_stabilized.mp4"):
        os.remove("dummy_stabilized.mp4")

async def main():
    try:
        await test_audio_trimmer()
        await test_video_to_audio()
        await test_video_stabilizer()
        print("\nAll tests passed successfully.")
    except Exception as e:
        print(f"\nTest failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
