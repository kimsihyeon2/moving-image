# Moving Image - RTX 3060 12GB AI Portrait Animation

RTX 3060 12GB에 최적화된 AI 포트레이트 애니메이션 파이프라인입니다.
이미지를 입력하면 말하는 영상으로 만들어주고, 여러 영상을 하나로 합칠 수 있습니다.

## 주요 기능

- **이미지 → 말하는 영상**: 사진을 입력하면 자연스럽게 말하는 영상 생성
- **TTS 자동 생성**: 텍스트를 입력하면 한국어/영어 음성 자동 생성
- **오디오 지원**: 직접 녹음한 음성 파일도 사용 가능
- **영상 합치기**: 여러 영상을 크로스페이드로 자연스럽게 연결
- **배경 음악**: BGM 추가 가능
- **VRAM 최적화**: RTX 3060 12GB에서 쾌적하게 동작

## 지원 모델

| 모델 | 용도 | VRAM 사용량 | 상태 |
|------|------|-------------|------|
| Hallo2 | 오디오 기반 립싱크 | ~8GB | ✅ 권장 |
| LivePortrait | 모션 전송 | ~6GB | ✅ 지원 |

## 빠른 시작

### 1. 설치

```bash
# 저장소 클론
git clone https://github.com/your-repo/moving-image.git
cd moving-image

# 자동 설치 (권장)
chmod +x setup.sh
./setup.sh

# 또는 수동 설치
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

### 2. 기본 사용법

```bash
# 가상환경 활성화
source venv/bin/activate

# 단일 이미지로 영상 만들기
python run.py --image inputs/photo.jpg --text "안녕하세요!"

# 여러 이미지 (JSON 설정 파일 사용)
python run.py --config example_tasks.json

# 도움말
python run.py --help
```

### 3. Python API 사용

```python
from src.pipeline import PortraitAnimationPipeline

# 파이프라인 생성
pipeline = PortraitAnimationPipeline()

# 태스크 추가
pipeline.add_task(
    image_path="inputs/person1.jpg",
    text="안녕하세요! 첫 번째 인사입니다.",
    voice="ko-KR-SunHiNeural"
)

pipeline.add_task(
    image_path="inputs/person2.jpg",
    text="반갑습니다!",
    voice="ko-KR-InJoonNeural"  # 남성 음성
)

# 실행 - 자동으로 영상 합치기
output = pipeline.run(
    output_name="final.mp4",
    transition="crossfade"
)
```

## 사용 가능한 음성

### 한국어 음성
| 이름 | 음성 ID | 설명 |
|------|---------|------|
| 선희 | ko-KR-SunHiNeural | 여성, 자연스러운 |
| 지민 | ko-KR-JiMinNeural | 여성 |
| 인준 | ko-KR-InJoonNeural | 남성 |
| 봉진 | ko-KR-BongJinNeural | 남성 |
| 국민 | ko-KR-GookMinNeural | 남성 |

### 영어 음성
| 이름 | 음성 ID | 설명 |
|------|---------|------|
| Jenny | en-US-JennyNeural | 미국 여성 |
| Guy | en-US-GuyNeural | 미국 남성 |
| Sonia | en-GB-SoniaNeural | 영국 여성 |
| Ryan | en-GB-RyanNeural | 영국 남성 |

## 파일 구조

```
moving-image/
├── run.py              # 메인 실행 스크립트
├── setup.sh            # 설치 스크립트
├── requirements.txt    # 의존성
├── example_tasks.json  # 예제 태스크 파일
├── src/
│   ├── pipeline.py     # 메인 파이프라인
│   ├── config.py       # 설정
│   ├── tts_engine.py   # TTS 엔진
│   ├── video_utils.py  # 비디오 유틸리티
│   └── animators/      # 애니메이터 모듈
├── inputs/             # 입력 이미지
├── outputs/            # 출력 영상
├── models/             # AI 모델
├── audio/              # 오디오 파일
└── examples/           # 예제 코드
```

## JSON 태스크 파일 형식

```json
{
    "tasks": [
        {
            "image_path": "inputs/photo1.jpg",
            "text": "말할 내용",
            "voice": "ko-KR-SunHiNeural",
            "animation_type": "hallo2"
        },
        {
            "image_path": "inputs/photo2.jpg",
            "audio_path": "audio/speech.wav",
            "animation_type": "hallo2"
        }
    ]
}
```

## 명령줄 옵션

```
입력 옵션:
  --image, -i       입력 이미지 경로
  --text, -t        TTS용 텍스트
  --audio, -a       오디오 파일 경로
  --config, -c      JSON 설정 파일

출력 옵션:
  --output, -o      출력 파일 경로 (기본: outputs/output.mp4)

애니메이션 옵션:
  --type            애니메이션 타입 (hallo2/liveportrait/static)
  --driving-video   LivePortrait용 드라이빙 비디오

TTS 옵션:
  --voice, -v       TTS 음성 (기본: ko-KR-SunHiNeural)
  --list-voices     사용 가능한 음성 목록

비디오 옵션:
  --transition      전환 효과 (none/crossfade)
  --bgm             배경 음악 파일
  --bgm-volume      배경 음악 볼륨 (0.0-1.0)
```

## 시스템 요구사항

- **GPU**: NVIDIA RTX 3060 12GB (권장) 또는 그 이상
- **CUDA**: 11.8 이상
- **Python**: 3.10 이상
- **FFmpeg**: 4.0 이상
- **RAM**: 16GB 이상 권장
- **저장공간**: 모델 다운로드 용 ~20GB

## 문제 해결

### CUDA Out of Memory
```bash
# FP32 대신 FP16 사용 (기본값)
python run.py --image photo.jpg --text "테스트"

# 그래도 안되면 해상도 낮추기 (config.py에서 output_resolution 수정)
```

### FFmpeg 오류
```bash
# FFmpeg 설치 확인
ffmpeg -version

# Ubuntu
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

### 모델 다운로드 실패
```bash
# 수동 다운로드
pip install huggingface_hub
huggingface-cli download fudan-generative-ai/hallo2 --local-dir ./models/hallo2/pretrained_models
```

## 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.
사용된 모델들의 라이선스를 확인해주세요:
- Hallo2: 연구 목적
- LivePortrait: Apache 2.0

## 참고 자료

- [Hallo2 GitHub](https://github.com/fudan-generative-vision/hallo2)
- [LivePortrait GitHub](https://github.com/KwaiVGI/LivePortrait)
- [edge-tts](https://github.com/rany2/edge-tts)
