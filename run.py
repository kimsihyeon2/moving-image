#!/usr/bin/env python3
"""
RTX 3060 12GB Optimized Portrait Animation Pipeline

Usage Examples:

1. Single image with text:
   python run.py --image photo.jpg --text "안녕하세요!"

2. Multiple images with text:
   python run.py --config tasks.json

3. Quick demo:
   python run.py --demo

Example tasks.json:
[
    {"image_path": "inputs/photo1.jpg", "text": "안녕하세요!"},
    {"image_path": "inputs/photo2.jpg", "text": "반갑습니다!", "voice": "ko-KR-InJoonNeural"},
    {"image_path": "inputs/photo3.jpg", "audio_path": "audio/speech.wav"}
]
"""

import argparse
import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import PortraitAnimationPipeline, animate_single_image
from src.tts_engine import KOREAN_VOICES, ENGLISH_VOICES


def create_demo_tasks():
    """Create demo tasks for testing"""
    return [
        {
            "image_path": "inputs/sample1.jpg",
            "text": "안녕하세요! RTX 3060으로 만든 AI 영상입니다.",
            "voice": "ko-KR-SunHiNeural"
        },
        {
            "image_path": "inputs/sample2.jpg",
            "text": "이렇게 여러 이미지를 하나의 영상으로 만들 수 있습니다.",
            "voice": "ko-KR-InJoonNeural"
        }
    ]


def main():
    parser = argparse.ArgumentParser(
        description="RTX 3060 12GB Optimized Portrait Animation Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    # Input options
    input_group = parser.add_argument_group("Input Options")
    input_group.add_argument(
        "--image", "-i",
        type=str,
        help="Path to single portrait image"
    )
    input_group.add_argument(
        "--text", "-t",
        type=str,
        help="Text for TTS (used with --image)"
    )
    input_group.add_argument(
        "--audio", "-a",
        type=str,
        help="Path to audio file (used with --image)"
    )
    input_group.add_argument(
        "--config", "-c",
        type=str,
        help="Path to tasks JSON config file"
    )
    input_group.add_argument(
        "--demo",
        action="store_true",
        help="Run demo with sample images"
    )

    # Output options
    output_group = parser.add_argument_group("Output Options")
    output_group.add_argument(
        "--output", "-o",
        type=str,
        default="outputs/output.mp4",
        help="Output video path (default: outputs/output.mp4)"
    )
    output_group.add_argument(
        "--output-dir",
        type=str,
        default="./outputs",
        help="Output directory (default: ./outputs)"
    )

    # Animation options
    anim_group = parser.add_argument_group("Animation Options")
    anim_group.add_argument(
        "--type",
        choices=["hallo2", "liveportrait", "static"],
        default="hallo2",
        help="Animation type (default: hallo2)"
    )
    anim_group.add_argument(
        "--driving-video",
        type=str,
        help="Driving video for LivePortrait"
    )

    # TTS options
    tts_group = parser.add_argument_group("TTS Options")
    tts_group.add_argument(
        "--voice", "-v",
        type=str,
        default="ko-KR-SunHiNeural",
        help="TTS voice (default: ko-KR-SunHiNeural)"
    )
    tts_group.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voices and exit"
    )

    # Video options
    video_group = parser.add_argument_group("Video Options")
    video_group.add_argument(
        "--transition",
        choices=["none", "crossfade"],
        default="crossfade",
        help="Transition type between clips (default: crossfade)"
    )
    video_group.add_argument(
        "--transition-duration",
        type=float,
        default=0.5,
        help="Transition duration in seconds (default: 0.5)"
    )
    video_group.add_argument(
        "--bgm",
        type=str,
        help="Background music file"
    )
    video_group.add_argument(
        "--bgm-volume",
        type=float,
        default=0.3,
        help="Background music volume 0.0-1.0 (default: 0.3)"
    )

    # System options
    sys_group = parser.add_argument_group("System Options")
    sys_group.add_argument(
        "--device",
        type=str,
        default="cuda",
        help="Device to use (default: cuda)"
    )
    sys_group.add_argument(
        "--fp32",
        action="store_true",
        help="Use FP32 instead of FP16 (slower but more stable)"
    )
    sys_group.add_argument(
        "--models-dir",
        type=str,
        default="./models",
        help="Models directory (default: ./models)"
    )

    args = parser.parse_args()

    # List voices and exit
    if args.list_voices:
        print("\n한국어 음성 (Korean Voices):")
        print("-" * 40)
        for name, voice_id in KOREAN_VOICES.items():
            print(f"  {name:15} : {voice_id}")

        print("\n영어 음성 (English Voices):")
        print("-" * 40)
        for name, voice_id in ENGLISH_VOICES.items():
            print(f"  {name:15} : {voice_id}")

        print("\n사용법: --voice ko-KR-SunHiNeural")
        return

    # Validate inputs
    if not args.image and not args.config and not args.demo:
        parser.error("Please provide --image, --config, or --demo")

    # Create pipeline
    pipeline = PortraitAnimationPipeline(
        output_dir=args.output_dir,
        models_dir=args.models_dir,
        device=args.device,
        use_fp16=not args.fp32
    )

    # Add tasks based on input mode
    if args.demo:
        print("\n🎬 Running demo mode...")
        tasks = create_demo_tasks()
        pipeline.add_tasks_from_dict(tasks)

    elif args.config:
        print(f"\n📋 Loading tasks from: {args.config}")
        pipeline.load_tasks(args.config)

    elif args.image:
        print(f"\n🖼️  Processing single image: {args.image}")
        pipeline.add_task(
            image_path=args.image,
            text=args.text,
            audio_path=args.audio,
            driving_video=args.driving_video,
            animation_type=args.type,
            voice=args.voice
        )

    # Run pipeline
    try:
        final_video = pipeline.run(
            output_name=Path(args.output).name,
            transition=args.transition,
            transition_duration=args.transition_duration,
            background_music=args.bgm,
            background_music_volume=args.bgm_volume
        )

        print(f"\n✅ Success! Output saved to: {final_video}")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
