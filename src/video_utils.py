"""
Video utilities for merging, audio mixing, and post-processing
"""
import os
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple, Union
import tempfile


def get_video_info(video_path: str) -> dict:
    """Get video information using ffprobe"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        video_path
    ]
    try:
        import json
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {}


def get_video_duration(video_path: str) -> float:
    """Get video duration in seconds"""
    info = get_video_info(video_path)
    try:
        return float(info.get("format", {}).get("duration", 0))
    except (TypeError, ValueError):
        return 0.0


def merge_videos_simple(
    video_paths: List[str],
    output_path: str,
    codec: str = "libx264",
    crf: int = 23
) -> str:
    """
    Merge multiple videos into one (simple concatenation)

    Args:
        video_paths: List of video file paths
        output_path: Output video path
        codec: Video codec
        crf: Quality (lower = better)

    Returns:
        Path to merged video
    """
    if not video_paths:
        raise ValueError("No videos to merge")

    if len(video_paths) == 1:
        # Just copy if single video
        import shutil
        shutil.copy(video_paths[0], output_path)
        return output_path

    # Create concat file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        for vp in video_paths:
            f.write(f"file '{os.path.abspath(vp)}'\n")
        concat_file = f.name

    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c:v", codec,
            "-crf", str(crf),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    finally:
        os.unlink(concat_file)

    return output_path


def merge_videos_with_crossfade(
    video_paths: List[str],
    output_path: str,
    fade_duration: float = 0.5,
    codec: str = "libx264",
    crf: int = 23
) -> str:
    """
    Merge videos with crossfade transitions

    Args:
        video_paths: List of video file paths
        output_path: Output video path
        fade_duration: Crossfade duration in seconds
        codec: Video codec
        crf: Quality

    Returns:
        Path to merged video
    """
    if not video_paths:
        raise ValueError("No videos to merge")

    if len(video_paths) == 1:
        import shutil
        shutil.copy(video_paths[0], output_path)
        return output_path

    # Build complex filter for crossfade
    inputs = []
    filter_parts = []

    # Get durations
    durations = [get_video_duration(vp) for vp in video_paths]

    for i, vp in enumerate(video_paths):
        inputs.extend(["-i", vp])

    # Build xfade filter chain
    n = len(video_paths)
    offset = 0

    for i in range(n):
        filter_parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];")
        filter_parts.append(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}];")

    # Chain crossfades
    prev_v = "v0"
    prev_a = "a0"

    for i in range(1, n):
        offset += durations[i-1] - fade_duration
        out_v = f"vout{i}" if i < n-1 else "vfinal"
        out_a = f"aout{i}" if i < n-1 else "afinal"

        filter_parts.append(
            f"[{prev_v}][v{i}]xfade=transition=fade:duration={fade_duration}:offset={offset}[{out_v}];"
        )
        filter_parts.append(
            f"[{prev_a}][a{i}]acrossfade=d={fade_duration}[{out_a}];"
        )

        prev_v = out_v
        prev_a = out_a

    # Remove trailing semicolon
    filter_complex = "".join(filter_parts).rstrip(";")

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[vfinal]",
        "-map", "[afinal]",
        "-c:v", codec,
        "-crf", str(crf),
        "-c:a", "aac",
        "-b:a", "192k",
        output_path
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError:
        # Fallback to simple merge if crossfade fails
        print("Crossfade failed, falling back to simple merge")
        return merge_videos_simple(video_paths, output_path, codec, crf)

    return output_path


def add_audio_to_video(
    video_path: str,
    audio_path: str,
    output_path: str,
    replace_audio: bool = False,
    audio_volume: float = 1.0
) -> str:
    """
    Add audio track to video

    Args:
        video_path: Input video path
        audio_path: Audio file path
        output_path: Output video path
        replace_audio: If True, replace existing audio; if False, mix
        audio_volume: Volume multiplier for new audio

    Returns:
        Path to output video
    """
    if replace_audio:
        # Replace audio entirely
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            output_path
        ]
    else:
        # Mix audio
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-filter_complex",
            f"[0:a][1:a]amix=inputs=2:duration=first:weights=1 {audio_volume}[aout]",
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            output_path
        ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def add_background_music(
    video_path: str,
    music_path: str,
    output_path: str,
    music_volume: float = 0.3,
    fade_in: float = 1.0,
    fade_out: float = 2.0
) -> str:
    """
    Add background music to video with fade in/out

    Args:
        video_path: Input video path
        music_path: Background music file path
        output_path: Output video path
        music_volume: Volume of background music (0.0-1.0)
        fade_in: Fade in duration in seconds
        fade_out: Fade out duration in seconds

    Returns:
        Path to output video
    """
    duration = get_video_duration(video_path)

    filter_complex = (
        f"[1:a]volume={music_volume},"
        f"afade=t=in:st=0:d={fade_in},"
        f"afade=t=out:st={duration - fade_out}:d={fade_out}[bg];"
        f"[0:a][bg]amix=inputs=2:duration=first[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", music_path,
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def create_video_from_image(
    image_path: str,
    output_path: str,
    duration: float = 5.0,
    fps: int = 25,
    resolution: Tuple[int, int] = (512, 512)
) -> str:
    """
    Create a static video from an image

    Args:
        image_path: Input image path
        output_path: Output video path
        duration: Video duration in seconds
        fps: Frames per second
        resolution: Output resolution (width, height)

    Returns:
        Path to output video
    """
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", image_path,
        "-c:v", "libx264",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        "-vf", f"scale={resolution[0]}:{resolution[1]}:force_original_aspect_ratio=decrease,pad={resolution[0]}:{resolution[1]}:(ow-iw)/2:(oh-ih)/2",
        "-r", str(fps),
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def resize_video(
    video_path: str,
    output_path: str,
    resolution: Tuple[int, int] = (512, 512)
) -> str:
    """Resize video to target resolution"""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", f"scale={resolution[0]}:{resolution[1]}:force_original_aspect_ratio=decrease,pad={resolution[0]}:{resolution[1]}:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264",
        "-crf", "18",
        "-c:a", "copy",
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def extract_audio(video_path: str, output_path: str) -> str:
    """Extract audio from video"""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def convert_audio_to_wav(audio_path: str, output_path: str, sample_rate: int = 16000) -> str:
    """Convert audio to WAV format (required by Hallo2)"""
    cmd = [
        "ffmpeg", "-y",
        "-i", audio_path,
        "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        "-ac", "1",
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


class VideoMerger:
    """High-level video merger with transitions"""

    def __init__(self, output_dir: str = "./outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.videos: List[str] = []

    def add_video(self, video_path: str):
        """Add a video to the merge queue"""
        self.videos.append(video_path)
        return self

    def add_videos(self, video_paths: List[str]):
        """Add multiple videos"""
        self.videos.extend(video_paths)
        return self

    def merge(
        self,
        output_name: str = "merged.mp4",
        transition: str = "none",
        transition_duration: float = 0.5,
        background_music: Optional[str] = None,
        music_volume: float = 0.3
    ) -> str:
        """
        Merge all added videos

        Args:
            output_name: Output filename
            transition: "none", "fade", or "crossfade"
            transition_duration: Duration of transition
            background_music: Optional background music path
            music_volume: Volume of background music

        Returns:
            Path to merged video
        """
        output_path = str(self.output_dir / output_name)

        if transition == "crossfade":
            merge_videos_with_crossfade(
                self.videos,
                output_path,
                fade_duration=transition_duration
            )
        else:
            merge_videos_simple(self.videos, output_path)

        # Add background music if provided
        if background_music:
            temp_path = output_path.replace(".mp4", "_temp.mp4")
            os.rename(output_path, temp_path)
            add_background_music(
                temp_path,
                background_music,
                output_path,
                music_volume=music_volume
            )
            os.unlink(temp_path)

        return output_path

    def clear(self):
        """Clear the video queue"""
        self.videos = []
        return self
