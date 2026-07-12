import os
import json
import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress, get_media_duration
import subprocess


async def run(params: dict):
    input_path = params.get("input_path", "").strip()
    target_mb = params.get("target_mb", "8").strip()
    output_folder = params.get("output_folder", "").strip()

    if not input_path:
        yield {"type": "error", "message": "Input path is required."}
        return

    input_path = os.path.expanduser(input_path)
    if not os.path.isfile(input_path):
        yield {"type": "error", "message": f"Input file '{input_path}' not found."}
        return

    try:
        target_size_bytes = float(target_mb) * 1024 * 1024
    except ValueError:
        yield {"type": "error", "message": "Target size must be a number."}
        return

    if not output_folder:
        output_folder = os.path.dirname(input_path) or '.'
    else:
        output_folder = os.path.expanduser(output_folder)
    os.makedirs(output_folder, exist_ok=True)

    filename = os.path.basename(input_path)
    name, ext = os.path.splitext(filename)
    output_file = os.path.join(output_folder, f"{name}-compressed{ext}")

    yield {"type": "log", "message": f"Analyzing file: {filename}"}
    duration = await get_media_duration(input_path)

    if duration <= 0:
        yield {"type": "error", "message": "Could not determine media duration."}
        return

    yield {"type": "log", "message": f"Duration: {duration:.2f} seconds. Calculating bitrates..."}

    
    
    target_bitrate = int((target_size_bytes * 8) / duration)

    
    audio_bitrate = 128000 
    video_bitrate = target_bitrate - audio_bitrate

    if video_bitrate < 100000: 
        audio_bitrate = 64000
        video_bitrate = max(64000, target_bitrate - audio_bitrate)

    video_bitrate_kb = int(video_bitrate / 1000)
    audio_bitrate_kb = int(audio_bitrate / 1000)

    yield {"type": "log", "message": f"Compressing: Target Video {video_bitrate_kb}kbps, Audio {audio_bitrate_kb}kbps"}

    
    
    yield {"type": "log", "message": "Starting compression pass 1..."}
    pass1_cmd = [
        'ffmpeg', '-y', '-i', input_path,
        '-c:v', 'libx264', '-b:v', f'{video_bitrate_kb}k',
        '-pass', '1', '-an', '-f', 'null', '/dev/null'
    ]
    
    try:
        has_error = False
        async for update in run_ffmpeg_with_progress(pass1_cmd, duration):
            if update["type"] == "progress":
                yield {"type": "progress", "percent": update["progress"] / 2.0}
            elif update["type"] == "error":
                has_error = True
                yield {"type": "error", "message": f"Compression failed in pass 1: {update['message'][:200]}..."}
            else:
                yield update
        
        if has_error:
            return

        yield {"type": "progress", "percent": 50.0}
        yield {"type": "log", "message": "Starting compression pass 2..."}
        pass2_cmd = [
            'ffmpeg', '-y', '-i', input_path,
            '-c:v', 'libx264', '-b:v', f'{video_bitrate_kb}k',
            '-pass', '2', '-c:a', 'aac', '-b:a', f'{audio_bitrate_kb}k',
            output_file
        ]
        
        has_error = False
        async for update in run_ffmpeg_with_progress(pass2_cmd, duration):
            if update["type"] == "progress":
                yield {"type": "progress", "percent": 50.0 + update["progress"] / 2.0}
            elif update["type"] == "error":
                has_error = True
                yield {"type": "error", "message": f"Compression failed in pass 2: {update['message'][:200]}..."}
            else:
                yield update
                
        if os.path.exists("ffmpeg2pass-0.log"):
            os.remove("ffmpeg2pass-0.log")
        if os.path.exists("ffmpeg2pass-0.log.mbtree"):
            os.remove("ffmpeg2pass-0.log.mbtree")

        if not has_error:
            yield {"type": "progress", "percent": 100.0}
            yield {"type": "log", "message": f"Saved compressed file: {output_file}"}
            yield {"type": "success", "message": f"Successfully compressed {filename} to {target_mb}MB target."}
            
    except Exception as e:
        yield {"type": "error", "message": f"Compression execution failed: {str(e)}"}
