import os
import subprocess
import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress, get_media_duration

async def run(params: dict):
    video_path = params.get("video_path", "").strip()
    angle = params.get("angle", "90").strip() 
    output_path = params.get("output_path", "").strip()
    
    if not video_path or not os.path.exists(video_path):
        yield {"type": "error", "message": "Valid video path is required."}
        return
        
    if not output_path:
        base, ext = os.path.splitext(video_path)
        output_path = f"{base}_rotated{ext}"
        
    yield {"type": "log", "message": f"Rotating/flipping video by filter '{angle}'..."}
    
    vf_filter = ""
    if angle == "90":
        vf_filter = "transpose=1"
    elif angle == "180":
        vf_filter = "transpose=2,transpose=2"
    elif angle == "270":
        vf_filter = "transpose=2"
    elif angle == "flip_h":
        vf_filter = "hflip"
    elif angle == "flip_v":
        vf_filter = "vflip"
        
    cmd = ["ffmpeg", "-y", "-i", video_path, "-vf", vf_filter, "-metadata:s:v", "rotate=0", output_path]
    
    try:
        duration = await get_media_duration(video_path)
        has_error = False
        async for update in run_ffmpeg_with_progress(cmd, duration):
            if update["type"] == "progress":
                yield {"type": "progress", "percent": update["progress"]}
            elif update["type"] == "error":
                has_error = True
                yield {"type": "error", "message": f"FFmpeg failed: {update['message']}"}
            else:
                yield update
        
        if not has_error:
            yield {"type": "success", "message": f"Video rotated successfully: {output_path}"}
            
    except Exception as e:
        yield {"type": "error", "message": f"Error running rotation: {str(e)}"}
