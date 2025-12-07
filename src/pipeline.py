"""
End-to-End Portrait Animation Pipeline
Optimized for RTX 3060 12GB

This pipeline takes images, animates them with speech/motion,
and combines them into a final video.
"""
import os
import tempfile
from pathlib import Path
from typing import List, Optional, Dict, Any, Union
from dataclasses import dataclass
import json

from .config import PipelineConfig, AnimationConfig
from .tts_engine import TTSEngine, text_to_audio
from .video_utils import (
    VideoMerger,
    merge_videos_simple,
    merge_videos_with_crossfade,
    add_audio_to_video,
    add_background_music,
    convert_audio_to_wav,
    create_video_from_image
)


@dataclass
class AnimationTask:
    """A single animation task"""
    image_path: str
    text: Optional[str] = None  # Text for TTS
    audio_path: Optional[str] = None  # Pre-recorded audio
    driving_video: Optional[str] = None  # For motion transfer
    animation_type: str = "hallo2"  # "hallo2" or "liveportrait"
    duration: float = 5.0
    voice: str = "ko-KR-SunHiNeural"
    output_path: Optional[str] = None


class PortraitAnimationPipeline:
    """
    Main pipeline for portrait animation

    Usage:
        pipeline = PortraitAnimationPipeline()

        # Add animation tasks
        pipeline.add_task("photo1.jpg", text="안녕하세요!")
        pipeline.add_task("photo2.jpg", text="반갑습니다!")

        # Or load from config file
        pipeline.load_tasks("tasks.json")

        # Run pipeline and get final video
        final_video = pipeline.run()
    """

    def __init__(
        self,
        output_dir: str = "./outputs",
        models_dir: str = "./models",
        device: str = "cuda",
        use_fp16: bool = True
    ):
        self.output_dir = Path(output_dir)
        self.models_dir = Path(models_dir)
        self.device = device
        self.use_fp16 = use_fp16

        # Create directories
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir = self.output_dir / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.audio_dir = self.output_dir / "audio"
        self.audio_dir.mkdir(parents=True, exist_ok=True)

        # Task queue
        self.tasks: List[AnimationTask] = []

        # TTS engine
        self.tts = TTSEngine(output_dir=str(self.audio_dir))

        # Animators (lazy loaded)
        self._hallo2 = None
        self._liveportrait = None

    @property
    def hallo2(self):
        """Lazy load Hallo2 animator"""
        if self._hallo2 is None:
            from .animators.hallo2_animator import Hallo2Animator
            self._hallo2 = Hallo2Animator(
                device=self.device,
                models_dir=str(self.models_dir),
                use_fp16=self.use_fp16
            )
        return self._hallo2

    @property
    def liveportrait(self):
        """Lazy load LivePortrait animator"""
        if self._liveportrait is None:
            from .animators.liveportrait_animator import LivePortraitAnimator
            self._liveportrait = LivePortraitAnimator(
                device=self.device,
                models_dir=str(self.models_dir),
                use_fp16=self.use_fp16
            )
        return self._liveportrait

    def add_task(
        self,
        image_path: str,
        text: Optional[str] = None,
        audio_path: Optional[str] = None,
        driving_video: Optional[str] = None,
        animation_type: str = "hallo2",
        duration: float = 5.0,
        voice: str = "ko-KR-SunHiNeural"
    ) -> "PortraitAnimationPipeline":
        """
        Add an animation task

        Args:
            image_path: Path to portrait image
            text: Text for TTS (generates audio automatically)
            audio_path: Path to pre-recorded audio file
            driving_video: Path to driving video (for LivePortrait)
            animation_type: "hallo2" (audio-driven) or "liveportrait" (motion transfer)
            duration: Video duration in seconds (for static)
            voice: TTS voice name

        Returns:
            self (for chaining)
        """
        task = AnimationTask(
            image_path=image_path,
            text=text,
            audio_path=audio_path,
            driving_video=driving_video,
            animation_type=animation_type,
            duration=duration,
            voice=voice
        )
        self.tasks.append(task)
        return self

    def add_tasks_from_dict(self, tasks: List[Dict[str, Any]]) -> "PortraitAnimationPipeline":
        """Add multiple tasks from list of dictionaries"""
        for task_dict in tasks:
            self.add_task(**task_dict)
        return self

    def load_tasks(self, json_path: str) -> "PortraitAnimationPipeline":
        """Load tasks from JSON file"""
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            tasks = data if isinstance(data, list) else data.get("tasks", [])
            self.add_tasks_from_dict(tasks)
        return self

    def clear_tasks(self) -> "PortraitAnimationPipeline":
        """Clear all tasks"""
        self.tasks = []
        return self

    def _generate_tts_audio(self, task: AnimationTask, index: int) -> str:
        """Generate TTS audio for a task"""
        filename = f"task_{index:03d}_tts.mp3"
        mp3_path = self.tts.synthesize(task.text, filename, task.voice)

        # Convert to WAV for Hallo2
        wav_path = str(self.audio_dir / f"task_{index:03d}_tts.wav")
        convert_audio_to_wav(mp3_path, wav_path)

        return wav_path

    def _prepare_audio(self, task: AnimationTask, index: int) -> Optional[str]:
        """Prepare audio for animation task"""
        if task.text:
            # Generate TTS audio
            return self._generate_tts_audio(task, index)
        elif task.audio_path:
            # Use provided audio, convert to WAV if needed
            if not task.audio_path.endswith(".wav"):
                wav_path = str(self.audio_dir / f"task_{index:03d}_converted.wav")
                convert_audio_to_wav(task.audio_path, wav_path)
                return wav_path
            return task.audio_path
        return None

    def _run_single_task(self, task: AnimationTask, index: int) -> str:
        """Run a single animation task"""
        print(f"\n{'='*50}")
        print(f"Processing task {index + 1}/{len(self.tasks)}")
        print(f"  Image: {task.image_path}")
        print(f"  Type: {task.animation_type}")
        print(f"{'='*50}")

        # Output path for this task
        output_path = str(self.temp_dir / f"task_{index:03d}_output.mp4")

        # Prepare audio if needed
        audio_path = self._prepare_audio(task, index)

        try:
            if task.animation_type == "hallo2" and audio_path:
                # Audio-driven animation
                self.hallo2.animate(
                    image_path=task.image_path,
                    output_path=output_path,
                    audio_path=audio_path
                )
            elif task.animation_type == "liveportrait" and task.driving_video:
                # Motion transfer animation
                self.liveportrait.animate(
                    image_path=task.image_path,
                    output_path=output_path,
                    driving_video=task.driving_video
                )
            else:
                # Fallback: create static video with audio
                print("  Using fallback: static video with audio")
                temp_video = str(self.temp_dir / f"task_{index:03d}_static.mp4")
                create_video_from_image(
                    task.image_path,
                    temp_video,
                    duration=task.duration
                )
                if audio_path:
                    add_audio_to_video(temp_video, audio_path, output_path, replace_audio=True)
                    os.unlink(temp_video)
                else:
                    os.rename(temp_video, output_path)

        except Exception as e:
            print(f"  Error: {e}")
            print("  Creating fallback static video...")
            create_video_from_image(
                task.image_path,
                output_path,
                duration=task.duration
            )

        task.output_path = output_path
        return output_path

    def run(
        self,
        output_name: str = "final_output.mp4",
        transition: str = "crossfade",
        transition_duration: float = 0.5,
        background_music: Optional[str] = None,
        background_music_volume: float = 0.3
    ) -> str:
        """
        Run the full pipeline

        Args:
            output_name: Name for final output video
            transition: Transition type ("none", "crossfade")
            transition_duration: Transition duration in seconds
            background_music: Optional background music file
            background_music_volume: Background music volume (0.0-1.0)

        Returns:
            Path to final video
        """
        if not self.tasks:
            raise ValueError("No tasks to process. Add tasks first!")

        print(f"\n{'#'*60}")
        print(f"Starting Pipeline: {len(self.tasks)} tasks")
        print(f"{'#'*60}")

        # Process each task
        video_paths = []
        for i, task in enumerate(self.tasks):
            video_path = self._run_single_task(task, i)
            video_paths.append(video_path)

        # Merge videos
        print(f"\n{'='*50}")
        print("Merging videos...")
        print(f"{'='*50}")

        final_path = str(self.output_dir / output_name)

        if transition == "crossfade":
            merge_videos_with_crossfade(
                video_paths,
                final_path,
                fade_duration=transition_duration
            )
        else:
            merge_videos_simple(video_paths, final_path)

        # Add background music if provided
        if background_music:
            print("Adding background music...")
            temp_path = final_path.replace(".mp4", "_temp.mp4")
            os.rename(final_path, temp_path)
            add_background_music(
                temp_path,
                background_music,
                final_path,
                music_volume=background_music_volume
            )
            os.unlink(temp_path)

        print(f"\n{'#'*60}")
        print(f"Pipeline complete!")
        print(f"Output: {final_path}")
        print(f"{'#'*60}")

        return final_path

    def cleanup_temp(self):
        """Clean up temporary files"""
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            self.temp_dir.mkdir(parents=True, exist_ok=True)


# Convenience function for quick single image animation
def animate_single_image(
    image_path: str,
    text: str,
    output_path: str = "./outputs/output.mp4",
    voice: str = "ko-KR-SunHiNeural"
) -> str:
    """
    Quick function to animate a single image with text

    Args:
        image_path: Path to portrait image
        text: Text to speak
        output_path: Output video path
        voice: TTS voice

    Returns:
        Path to output video
    """
    pipeline = PortraitAnimationPipeline()
    pipeline.add_task(image_path, text=text, voice=voice)
    return pipeline.run(output_name=Path(output_path).name)


# Convenience function for batch processing
def animate_batch(
    tasks: List[Dict[str, Any]],
    output_path: str = "./outputs/batch_output.mp4",
    **merge_kwargs
) -> str:
    """
    Animate multiple images and merge into one video

    Args:
        tasks: List of task dictionaries with keys:
            - image_path: Path to image
            - text: Text for TTS (optional)
            - audio_path: Audio file path (optional)
        output_path: Output video path
        **merge_kwargs: Additional merge options

    Returns:
        Path to output video
    """
    pipeline = PortraitAnimationPipeline()
    pipeline.add_tasks_from_dict(tasks)
    return pipeline.run(output_name=Path(output_path).name, **merge_kwargs)
