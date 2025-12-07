"""
Configuration for RTX 3060 12GB Optimized Pipeline
"""
from dataclasses import dataclass, field
from typing import Optional, List, Literal
from pathlib import Path


@dataclass
class AnimationConfig:
    """Configuration for a single image animation task"""
    image_path: str
    # Animation type: 'liveportrait' for motion transfer, 'hallo2' for audio-driven
    animation_type: Literal["liveportrait", "hallo2"] = "hallo2"

    # For LivePortrait: driving video path
    driving_video: Optional[str] = None

    # For Hallo2: audio source (file path or text for TTS)
    audio_source: Optional[str] = None

    # If audio_source is text, use TTS to generate audio
    use_tts: bool = False
    tts_voice: str = "ko-KR-SunHiNeural"  # Korean female voice

    # Output settings
    duration: float = 5.0  # seconds
    fps: int = 25
    output_resolution: tuple = (512, 512)

    # RTX 3060 optimization
    use_fp16: bool = True
    batch_size: int = 1


@dataclass
class PipelineConfig:
    """Main pipeline configuration"""
    # Input/Output paths
    input_dir: str = "./inputs"
    output_dir: str = "./outputs"
    temp_dir: str = "./temp"
    models_dir: str = "./models"

    # Animation tasks
    tasks: List[AnimationConfig] = field(default_factory=list)

    # Final video settings
    merge_videos: bool = True
    final_video_name: str = "final_output.mp4"
    transition_type: Literal["none", "fade", "crossfade"] = "crossfade"
    transition_duration: float = 0.5  # seconds

    # Audio settings
    background_music: Optional[str] = None
    background_music_volume: float = 0.3

    # RTX 3060 12GB Optimization
    device: str = "cuda"
    use_xformers: bool = True
    enable_vram_optimization: bool = True
    offload_to_cpu: bool = True  # Offload models to CPU when not in use

    # Video quality
    output_codec: str = "libx264"
    output_quality: int = 23  # CRF value (lower = better quality)

    def add_task(
        self,
        image_path: str,
        text: Optional[str] = None,
        audio_file: Optional[str] = None,
        driving_video: Optional[str] = None,
        animation_type: str = "hallo2",
        duration: float = 5.0,
        **kwargs
    ):
        """Add an animation task"""
        task = AnimationConfig(
            image_path=image_path,
            animation_type=animation_type,
            driving_video=driving_video,
            duration=duration,
            **kwargs
        )

        if text:
            task.audio_source = text
            task.use_tts = True
        elif audio_file:
            task.audio_source = audio_file
            task.use_tts = False

        self.tasks.append(task)
        return self


# RTX 3060 preset - optimized for 12GB VRAM
RTX_3060_PRESET = PipelineConfig(
    device="cuda",
    use_xformers=True,
    enable_vram_optimization=True,
    offload_to_cpu=True,
)


def get_optimal_config_for_gpu(vram_gb: int = 12) -> PipelineConfig:
    """Get optimal configuration based on GPU VRAM"""
    config = PipelineConfig()

    if vram_gb <= 8:
        # Very aggressive optimization
        config.enable_vram_optimization = True
        config.offload_to_cpu = True
        config.use_xformers = True
        for task in config.tasks:
            task.output_resolution = (384, 384)
            task.use_fp16 = True
    elif vram_gb <= 12:
        # RTX 3060 settings
        config.enable_vram_optimization = True
        config.offload_to_cpu = True
        config.use_xformers = True
    else:
        # Higher VRAM GPUs
        config.enable_vram_optimization = False
        config.offload_to_cpu = False

    return config
