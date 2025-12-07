#!/usr/bin/env python3
"""
간단한 사용 예제 - RTX 3060 Portrait Animation

이 예제는 기본적인 사용법을 보여줍니다.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import PortraitAnimationPipeline


def example_single_image():
    """단일 이미지 애니메이션 예제"""
    print("\n=== 단일 이미지 예제 ===")

    pipeline = PortraitAnimationPipeline()

    # 이미지에 텍스트로 말하게 하기
    pipeline.add_task(
        image_path="inputs/my_photo.jpg",
        text="안녕하세요! AI가 저를 말하게 만들었어요!",
        voice="ko-KR-SunHiNeural"  # 한국어 여성 음성
    )

    # 실행
    output = pipeline.run(output_name="single_output.mp4")
    print(f"출력: {output}")


def example_multiple_images():
    """여러 이미지를 하나의 영상으로 합치기"""
    print("\n=== 다중 이미지 예제 ===")

    pipeline = PortraitAnimationPipeline()

    # 첫 번째 사람
    pipeline.add_task(
        image_path="inputs/photo1.jpg",
        text="안녕하세요! 첫 번째 인사입니다.",
        voice="ko-KR-SunHiNeural"
    )

    # 두 번째 사람 (남성 음성)
    pipeline.add_task(
        image_path="inputs/photo2.jpg",
        text="저는 두 번째 사람입니다. 반갑습니다!",
        voice="ko-KR-InJoonNeural"
    )

    # 세 번째 사람 (기존 오디오 파일 사용)
    pipeline.add_task(
        image_path="inputs/photo3.jpg",
        audio_path="audio/recorded_speech.wav"
    )

    # 크로스페이드 효과로 합치기
    output = pipeline.run(
        output_name="multi_output.mp4",
        transition="crossfade",
        transition_duration=0.5
    )

    print(f"출력: {output}")


def example_with_background_music():
    """배경 음악이 있는 영상 만들기"""
    print("\n=== 배경 음악 예제 ===")

    pipeline = PortraitAnimationPipeline()

    pipeline.add_task(
        image_path="inputs/presenter.jpg",
        text="이 영상에는 배경 음악이 깔려있습니다."
    )

    pipeline.add_task(
        image_path="inputs/guest.jpg",
        text="음악과 함께 더 멋진 영상이 완성되었네요!"
    )

    output = pipeline.run(
        output_name="with_bgm.mp4",
        background_music="audio/background_music.mp3",
        background_music_volume=0.2  # 20% 볼륨
    )

    print(f"출력: {output}")


def example_from_json():
    """JSON 파일에서 태스크 로드하기"""
    print("\n=== JSON 설정 예제 ===")

    pipeline = PortraitAnimationPipeline()

    # JSON 파일에서 태스크 로드
    pipeline.load_tasks("example_tasks.json")

    # 실행
    output = pipeline.run()
    print(f"출력: {output}")


def example_different_voices():
    """다양한 음성 사용 예제"""
    print("\n=== 다양한 음성 예제 ===")

    # 사용 가능한 한국어 음성들
    korean_voices = {
        "여성1": "ko-KR-SunHiNeural",    # 선희
        "여성2": "ko-KR-JiMinNeural",    # 지민
        "남성1": "ko-KR-InJoonNeural",   # 인준
        "남성2": "ko-KR-BongJinNeural",  # 봉진
        "남성3": "ko-KR-GookMinNeural",  # 국민
    }

    pipeline = PortraitAnimationPipeline()

    for voice_name, voice_id in korean_voices.items():
        pipeline.add_task(
            image_path="inputs/speaker.jpg",
            text=f"저는 {voice_name} 음성입니다.",
            voice=voice_id
        )

    output = pipeline.run(output_name="voice_demo.mp4")
    print(f"출력: {output}")


if __name__ == "__main__":
    print("=" * 50)
    print("RTX 3060 Portrait Animation - 사용 예제")
    print("=" * 50)

    # 원하는 예제 선택해서 실행
    # example_single_image()
    # example_multiple_images()
    # example_with_background_music()
    # example_from_json()
    # example_different_voices()

    print("\n위 함수들 중 하나를 주석 해제하고 실행하세요!")
    print("먼저 inputs/ 폴더에 이미지를 넣어주세요.")
