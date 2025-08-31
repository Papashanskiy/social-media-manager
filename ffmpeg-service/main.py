import os
import subprocess
import asyncio
from typing import Dict, Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from PIL import Image


app = FastAPI(title="Media Processing Service", version="1.0.0")


class ProcessRequest(BaseModel):
    file_path: str
    media_type: str  # 'image' or 'video'


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "ffmpeg-processing"}


@app.post("/process")
async def process_media(request: ProcessRequest) -> Dict[str, Any]:
    """Process media file for Instagram compatibility"""
    if not os.path.exists(request.file_path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        if request.media_type == "image":
            return await process_image(request.file_path)
        elif request.media_type == "video":
            return await process_video(request.file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported media type")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


async def process_image(file_path: str) -> Dict[str, Any]:
    """Process image for Instagram requirements"""
    try:
        with Image.open(file_path) as img:
            original_width, original_height = img.size

            # Convert to RGB if necessary (for PNG with transparency)
            if img.mode in ("RGBA", "LA", "P"):
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                background.paste(
                    img, mask=img.split()[-1] if img.mode == "RGBA" else None
                )
                img = background

            # Resize if width > 1080px
            if original_width > 1080:
                ratio = 1080 / original_width
                new_height = int(original_height * ratio)
                img = img.resize((1080, new_height), Image.Resampling.LANCZOS)

            # Save as JPEG with high quality
            output_path = file_path.rsplit(".", 1)[0] + ".jpg"
            img.save(output_path, "JPEG", quality=95, optimize=True)

            # Replace original file
            if output_path != file_path:
                os.replace(output_path, file_path)

            final_width, final_height = img.size
            file_size = os.path.getsize(file_path)

            return {
                "status": "success",
                "width": final_width,
                "height": final_height,
                "file_size": file_size,
                "format": "jpg",
            }
    except Exception as e:
        raise Exception(f"Image processing failed: {str(e)}")


async def process_video(file_path: str) -> Dict[str, Any]:
    """Process video for Instagram requirements"""
    try:
        # Get video info first
        probe_cmd = [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            file_path,
        ]

        probe_result = await run_command(probe_cmd)
        if probe_result.returncode != 0:
            raise Exception("Failed to probe video file")

        import json

        probe_data = json.loads(probe_result.stdout)
        video_stream = next(
            (s for s in probe_data["streams"] if s["codec_type"] == "video"), None
        )

        if not video_stream:
            raise Exception("No video stream found")

        original_width = int(video_stream["width"])
        original_height = int(video_stream["height"])
        duration = float(probe_data["format"]["duration"])

        # Prepare ffmpeg command for Instagram-compatible video
        output_path = file_path.rsplit(".", 1)[0] + "_processed.mp4"

        # Instagram video requirements:
        # - Max resolution: 720p
        # - Frame rate: max 30fps
        # - Format: MP4 (H.264 + AAC)
        # - Duration: 3-60 seconds

        ffmpeg_cmd = [
            "ffmpeg",
            "-i",
            file_path,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "23",
            "-maxrate",
            "1M",
            "-bufsize",
            "2M",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-ac",
            "2",
            "-ar",
            "44100",
            "-r",
            "30",  # 30fps max
            "-f",
            "mp4",
            "-movflags",
            "+faststart",
            "-y",  # Overwrite output file
            output_path,
        ]

        # Add scaling filter if needed (max 720p)
        if original_width > 720:
            scale_filter = "scale=720:-2"
            ffmpeg_cmd.insert(-2, "-vf")
            ffmpeg_cmd.insert(-2, scale_filter)

        # Run ffmpeg command
        result = await run_command(ffmpeg_cmd)
        if result.returncode != 0:
            raise Exception(f"FFmpeg processing failed: {result.stderr}")

        # Replace original file with processed version
        os.replace(output_path, file_path)

        # Get final file info
        final_size = os.path.getsize(file_path)

        # Calculate final dimensions
        final_width = min(original_width, 720)
        final_height = (
            int(original_height * (final_width / original_width))
            if original_width > 720
            else original_height
        )

        return {
            "status": "success",
            "width": final_width,
            "height": final_height,
            "duration": duration,
            "file_size": final_size,
            "format": "mp4",
        }

    except Exception as e:
        raise Exception(f"Video processing failed: {str(e)}")


async def run_command(cmd: list) -> subprocess.CompletedProcess:
    """Run command asynchronously"""
    process = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()

    return subprocess.CompletedProcess(
        args=cmd,
        returncode=process.returncode,
        stdout=stdout.decode(),
        stderr=stderr.decode(),
    )
