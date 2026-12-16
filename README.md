# Moving Image — RTX 3060 12GB AI Portrait Animation

RTX 3060 12GB 환경에 맞춘 **AI 포트레이트 애니메이션 파이프라인**입니다.
인물 사진 한 장과 텍스트(또는 녹음 파일)를 넣으면 말하는 영상을 만들고, 여러 인물의 영상을 하나의 영상으로 이어 붙일 수 있습니다.

## 주요 기능

- **이미지 → 말하는 영상**: 인물 사진 + 텍스트(TTS) 또는 오디오 파일로 립싱크 영상 생성
- **TTS 자동 생성**: `edge-tts`로 한국어/영어 음성 합성 (API 키 불필요)
- **오디오 지원**: 직접 녹음한 WAV/MP3 등 오디오 파일 사용 가능
- **영상 합치기**: 여러 클립을 단순 이어붙이기 또는 크로스페이드로 연결
- **배경 음악(BGM)**: 완성 영상에 BGM 추가 및 볼륨 조절
- **VRAM 최적화**: FP16, xFormers, 모델 지연 로딩(lazy loading)으로 12GB VRAM에 맞춤

## 지원 모델

| 모델 | 용도 | 대략 VRAM | 비고 |
|------|------|-----------|------|
| **Hallo2** (`hallo2`) | 오디오 기반 립싱크 | ~8GB | 기본 애니메이션 타입 |
| **LivePortrait** (`liveportrait`) | 드라이빙 영상의 모션 전이 | ~6GB | `--driving-video` 필요 |
| `static` | 애니메이션 없이 정지 이미지 + 오디오 | - | `create_video_from_image` 경로 |

모델은 첫 실행 시 `src/animators/`가 자동으로 준비합니다.
- `models/hallo2/`에 [Hallo2](https://github.com/fudan-generative-vision/hallo2) 저장소를 클론하고 의존성을 설치한 뒤 `fudan-generative-ai/hallo2` 가중치를 Hugging Face에서 내려받습니다.
- `models/LivePortrait/`에 [LivePortrait](https://github.com/KwaiVGI/LivePortrait) 저장소를 클론하고 `KwaiVGI/LivePortrait` 가중치를 내려받습니다.

> 첫 실행은 저장소 클론·pip 설치·가중치 다운로드 때문에 시간이 걸리고, 모델 폴더 기준 약 20GB의 디스크 공간이 필요합니다. 네트워크나 CUDA 환경에 따라 업스트림 의존성 설치가 실패할 수 있으니, 그 경우 각 저장소의 `requirements.txt` 안내를 따라 수동으로 설치하세요.

## 빠른 시작

### 1. 설치

```bash
git clone https://github.com/kimsihyeon2/moving-image.git
cd moving-image

# 자동 설치 (Python 3.10+, CUDA, FFmpeg 확인 후 venv 생성·의존성 설치·폴더 생성)
chmod +x setup.sh
./setup.sh

# 또는 수동 설치
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
mkdir -p inputs outputs models audio temp
```

### 2. 기본 사용법

```bash
source venv/bin/activate

# 단일 이미지로 영상 만들기 (텍스트 → TTS)
python run.py --image inputs/photo.jpg --text "안녕하세요!"

# 직접 녹음한 오디오 사용
python run.py --image inputs/photo.jpg --audio audio/speech.wav

# 여러 이미지 (JSON 설정 파일)
python run.py --config example_tasks.json

# 데모
python run.py --demo

# 도움말
python run.py --help
```

### 3. Python API 사용

```python
from src.pipeline import PortraitAnimationPipeline

pipeline = PortraitAnimationPipeline()

pipeline.add_task(
    image_path="inputs/person1.jpg",
    text="안녕하세요! 첫 번째 인사입니다.",
    voice="ko-KR-SunHiNeural",
)

pipeline.add_task(
    image_path="inputs/person2.jpg",
    text="반갑습니다!",
    voice="ko-KR-InJoonNeural",  # 남성 음성
)

# 실행 — 클립 생성 후 크로스페이드로 합치기
output = pipeline.run(
    output_name="final.mp4",
    transition="crossfade",
    transition_duration=0.5,
)
print(output)
```

## 사용 가능한 음성 (`edge-tts`)

### 한국어
| 이름 | 음성 ID | 설명 |
|------|---------|------|
| 선희 | `ko-KR-SunHiNeural` | 여성, 자연스러운 (기본값) |
| 지민 | `ko-KR-JiMinNeural` | 여성 |
| 인준 | `ko-KR-InJoonNeural` | 남성 |
| 봉진 | `ko-KR-BongJinNeural` | 남성 |
| 국민 | `ko-KR-GookMinNeural` | 남성 |
| 서현 | `ko-KR-SeoHyeonNeural` | 여성 (어린 목소리) |
| 현수 | `ko-KR-HyunsuNeural` | 남성 (성숙한 목소리) |

### 영어
| 이름 | 음성 ID | 설명 |
|------|---------|------|
| Jenny | `en-US-JennyNeural` | 미국 여성 |
| Guy | `en-US-GuyNeural` | 미국 남성 |
| Sonia | `en-GB-SoniaNeural` | 영국 여성 |
| Ryan | `en-GB-RyanNeural` | 영국 남성 |

전체 목록은 `python run.py --list-voices` 또는 `python run.py --help`로 확인할 수 있습니다.

## 명령줄 옵션

```
입력 옵션:
  --image, -i          입력 이미지 경로
  --text, -t           TTS용 텍스트
  --audio, -a          오디오 파일 경로
  --config, -c         JSON 태스크 파일
  --demo               샘플 태스크로 데모 실행

출력 옵션:
  --output, -o         출력 파일 경로 (기본: outputs/output.mp4)
  --output-dir         출력 디렉터리 (기본: ./outputs)

애니메이션 옵션:
  --type               hallo2 | liveportrait | static (기본: hallo2)
  --driving-video      LivePortrait용 드라이빙 비디오

TTS 옵션:
  --voice, -v          TTS 음성 (기본: ko-KR-SunHiNeural)
  --list-voices        사용 가능한 음성 목록 출력

비디오 옵션:
  --transition         none | crossfade (기본: crossfade)
  --transition-duration 전환 길이(초, 기본: 0.5)
  --bgm                배경 음악 파일
  --bgm-volume         배경 음악 볼륨 0.0–1.0 (기본: 0.3)

시스템 옵션:
  --device             cuda | cpu (기본: cuda)
  --fp32               FP32 사용 (기본은 FP16)
  --models-dir         모델 디렉터리 (기본: ./models)
```

## JSON 태스크 파일 형식

`--config`로 넘기는 JSON은 태스크 **리스트**이거나 `{"tasks": [...]}` 형태일 수 있습니다 (`load_tasks`는 두 형식을 모두 읽습니다).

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

전체 예시는 [`example_tasks.json`](example_tasks.json)과 [`examples/simple_usage.py`](examples/simple_usage.py)에 있습니다.
(참고: `example_tasks.json`의 `output_settings` 블록은 현재 파이프라인이 읽지 않으므로, 전환 효과·BGM·출력 파일명은 CLI 옵션이나 `pipeline.run(...)` 인자로 지정하세요.)

## 파일 구조

```
moving-image/
├── run.py                  # CLI 진입점
├── setup.sh                # 환경 확인 + venv 생성 + 의존성 설치 스크립트
├── requirements.txt        # Python 의존성
├── example_tasks.json      # 예제 태스크 파일
├── examples/
│   └── simple_usage.py     # Python API 사용 예제
├── src/
│   ├── pipeline.py         # PortraitAnimationPipeline: 태스크 실행·병합·BGM
│   ├── config.py           # AnimationConfig / PipelineConfig, VRAM별 프리셋
│   ├── tts_engine.py       # edge-tts 기반 TTS 엔진
│   ├── video_utils.py      # 영상 병합(FFmpeg), 오디오 변환, 리사이즈 등
│   └── animators/
│       ├── base.py         # BaseAnimator 추상 클래스
│       ├── hallo2_animator.py
│       └── liveportrait_animator.py
├── inputs/                 # 입력 이미지 (직접 생성)
├── outputs/                # 출력 영상 + 임시/오디오 산출물
├── models/                 # Hallo2 / LivePortrait 저장소·가중치 (자동 준비)
└── audio/                  # 입력 오디오 (직접 생성)
```

## 시스템 요구사항

- **GPU**: NVIDIA RTX 3060 12GB (권장) 또는 그 이상
- **CUDA**: 11.8 이상 (setup.sh는 cu118 PyTorch 휠을 설치)
- **Python**: 3.10 이상
- **FFmpeg**: 4.0 이상
- **RAM**: 16GB 이상 권장
- **저장공간**: 모델 다운로드용 약 20GB

## 문제 해결

### CUDA Out of Memory
- 기본값은 FP16입니다. 더 줄여야 하면 `src/config.py`의 `output_resolution`을 낮추거나 `--device cpu`로 테스트하세요.
- 영상 길이(`duration`)를 줄이거나 다른 GPU 프로세스를 종료하세요.

### FFmpeg 오류
```bash
ffmpeg -version
# Ubuntu
sudo apt-get install -y ffmpeg
# macOS
brew install ffmpeg
```

### 모델 다운로드 실패
```bash
pip install huggingface_hub
huggingface-cli download fudan-generative-ai/hallo2 --local-dir ./models/hallo2/pretrained_models
```

### Hallo2 / LivePortrait 설치 실패
첫 실행 시 `models/` 아래에 업스트림 저장소를 클론하고 `pip install -r requirements.txt`를 실행합니다. 실패하면 해당 저장소를 직접 클론해 `models/hallo2`, `models/LivePortrait`에 두고 의존성을 수동 설치하세요.

## 라이선스

이 저장소의 코드는 [MIT License](LICENSE) 하에 배포됩니다.
사용되는 외부 모델은 각자의 라이선스를 따릅니다.
- Hallo2: 연구 목적 (업스트림 라이선스 확인)
- LivePortrait: Apache 2.0
- edge-tts: MIT

## 참고 자료

- [Hallo2 GitHub](https://github.com/fudan-generative-vision/hallo2)
- [LivePortrait GitHub](https://github.com/KwaiVGI/LivePortrait)
- [edge-tts](https://github.com/rany2/edge-tts)
- [Hugging Face: fudan-generative-ai/hallo2](https://huggingface.co/fudan-generative-ai/hallo2)
- [Hugging Face: KwaiVGI/LivePortrait](https://huggingface.co/KwaiVGI/LivePortrait)
