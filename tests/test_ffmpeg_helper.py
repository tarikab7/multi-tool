import pytest
import pytest_asyncio
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from tools.ffmpeg_helper import (
    parse_time_to_seconds,
    get_media_duration,
    run_ffmpeg_with_progress
)

def test_parse_time_to_seconds():
    # Test valid HH:MM:SS format
    assert parse_time_to_seconds("01:02:03") == 3723.0
    assert parse_time_to_seconds("00:00:05") == 5.0
    assert parse_time_to_seconds("10:00:00") == 36000.0

    # Test valid MM:SS format
    assert parse_time_to_seconds("05:30") == 330.0
    assert parse_time_to_seconds("00:45.5") == 45.5

    # Test seconds only
    assert parse_time_to_seconds("15.2") == 15.2
    assert parse_time_to_seconds("120") == 120.0

    # Test empty or whitespace string
    assert parse_time_to_seconds("") == 0.0
    assert parse_time_to_seconds("   ") == 0.0

    # Test invalid format
    assert parse_time_to_seconds("invalid") == 0.0

@pytest.mark.asyncio
@patch("asyncio.create_subprocess_exec")
async def test_get_media_duration_success(mock_create_subprocess_exec):
    # Mock process and its communicate method
    mock_process = AsyncMock()
    mock_process.communicate.return_value = (b"120.5\n", b"")
    mock_create_subprocess_exec.return_value = mock_process

    duration = await get_media_duration("dummy.mp4")
    
    assert duration == 120.5
    mock_create_subprocess_exec.assert_called_once_with(
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", "dummy.mp4",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

@pytest.mark.asyncio
@patch("asyncio.create_subprocess_exec")
async def test_get_media_duration_failure(mock_create_subprocess_exec):
    # Mock process returning an invalid float string
    mock_process = AsyncMock()
    mock_process.communicate.return_value = (b"invalid_duration\n", b"")
    mock_create_subprocess_exec.return_value = mock_process

    duration = await get_media_duration("dummy.mp4")
    
    assert duration == 0.0

@pytest.mark.asyncio
@patch("asyncio.create_subprocess_exec")
async def test_run_ffmpeg_with_progress_success(mock_create_subprocess_exec):
    mock_process = AsyncMock()
    mock_process.returncode = 0
    
    # Simulate stderr output with progress
    # We yield parts to simulate readuntil(b'\r')
    outputs = [
        b"frame=  100 fps= 30 q=28.0 size=    2048kB time=00:00:03.33 bitrate=5000.0kbits/s speed= 1.1x    \r",
        b"frame=  200 fps= 30 q=28.0 size=    4096kB time=00:00:06.66 bitrate=5000.0kbits/s speed= 1.1x    \r",
        b"frame=  300 fps= 30 q=28.0 size=    6144kB time=00:00:10.00 bitrate=5000.0kbits/s speed= 1.1x    \r",
        b"" # End of stream
    ]
    
    async def side_effect_readuntil(*args, **kwargs):
        if not outputs:
            raise asyncio.exceptions.IncompleteReadError(b'', None)
        out = outputs.pop(0)
        if not out:
            raise asyncio.exceptions.IncompleteReadError(b'', None)
        return out
        
    mock_process.stderr.readuntil.side_effect = side_effect_readuntil
    mock_create_subprocess_exec.return_value = mock_process

    cmd = ["ffmpeg", "-i", "input.mp4", "output.mp4"]
    duration = 10.0 # 10 seconds total

    progress_events = []
    async for event in run_ffmpeg_with_progress(cmd, duration):
        progress_events.append(event)
        
    assert len(progress_events) == 3
    assert progress_events[0]["type"] == "progress"
    assert progress_events[0]["progress"] == pytest.approx(33.3)
    assert progress_events[1]["type"] == "progress"
    assert progress_events[1]["progress"] == pytest.approx(66.6)
    assert progress_events[2]["type"] == "progress"
    assert progress_events[2]["progress"] == pytest.approx(100.0)

@pytest.mark.asyncio
@patch("asyncio.create_subprocess_exec")
async def test_run_ffmpeg_with_progress_error(mock_create_subprocess_exec):
    mock_process = AsyncMock()
    mock_process.returncode = 1
    
    outputs = [
        b"some error occurred while parsing\n\r",
        b""
    ]
    
    async def side_effect_readuntil(*args, **kwargs):
        if not outputs:
            raise asyncio.exceptions.IncompleteReadError(b'', None)
        out = outputs.pop(0)
        if not out:
            raise asyncio.exceptions.IncompleteReadError(b'', None)
        return out
        
    mock_process.stderr.readuntil.side_effect = side_effect_readuntil
    mock_create_subprocess_exec.return_value = mock_process

    cmd = ["ffmpeg", "-i", "input.mp4", "output.mp4"]
    duration = 10.0

    events = []
    async for event in run_ffmpeg_with_progress(cmd, duration):
        events.append(event)
        
    assert len(events) == 1
    assert events[0] == {"type": "error", "message": "FFmpeg failed: some error occurred while parsing"}
