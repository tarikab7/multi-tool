import os
import subprocess
import asyncio
from tools.ffmpeg_helper import run_ffmpeg_with_progress, get_media_duration

async def run(params: dict):
    gif_path = params.get("gif_path", "").strip()
    output_path = params.get("output_path", "").strip()
    
    if not gif_path or not os.path.exists(gif_path):
        yield {"type": "error", "message": "Valid GIF path is required."}
        return
        
    if not output_path:
        base, _ = os.path.splitext(gif_path)
        output_path = f"{base}.mp4"
        
    yield {"type": "log", "message": "Converting animated GIF to H.264 MP4 stream..."}
    
    
    cmd = ["ffmpeg", "-y", "-i", gif_path, "-movflags", "+faststart", "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", output_path]
    
    try:
        duration = await get_media_duration(gif_path)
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
            yield {"type": "success", "message": f"GIF converted to MP4: {output_path}"}
            
    except Exception as e:
        yield {"type": "error", "message": f"Error running conversion: {str(e)}"}
