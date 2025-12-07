"""
Moving Image - RTX 3060 12GB Optimized AI Portrait Animation Pipeline

This package provides end-to-end portrait animation capabilities:
- Audio-driven animation (Hallo2)
- Motion transfer (LivePortrait)
- Text-to-Speech (edge-tts)
- Video merging with transitions
"""

from .pipeline import (
    PortraitAnimationPipeline,
    AnimationTask,
    animate_single_image,
    animate_batch
)
from .config import PipelineConfig, AnimationConfig
from .tts_engine import TTSEngine, text_to_audio
from .video_utils import VideoMerger

__version__ = "1.0.0"
__all__ = [
    "PortraitAnimationPipeline",
    "AnimationTask",
    "animate_single_image",
    "animate_batch",
    "PipelineConfig",
    "AnimationConfig",
    "TTSEngine",
    "text_to_audio",
    "VideoMerger",
]
