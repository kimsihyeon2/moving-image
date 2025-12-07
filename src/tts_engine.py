"""
Text-to-Speech Engine using edge-tts (Free, no API key required)
Optimized for Korean and multiple languages
"""
import asyncio
import os
from pathlib import Path
from typing import Optional
import edge_tts


# Available Korean voices
KOREAN_VOICES = {
    "female_1": "ko-KR-SunHiNeural",      # 선희 - 여성, 자연스러운
    "female_2": "ko-KR-JiMinNeural",      # 지민 - 여성
    "male_1": "ko-KR-InJoonNeural",       # 인준 - 남성
    "male_2": "ko-KR-BongJinNeural",      # 봉진 - 남성
    "male_3": "ko-KR-GookMinNeural",      # 국민 - 남성
    "female_child": "ko-KR-SeoHyeonNeural", # 서현 - 여성 (어린)
    "male_senior": "ko-KR-HyunsuNeural",   # 현수 - 남성 (성숙한)
}

# Available English voices
ENGLISH_VOICES = {
    "female_us": "en-US-JennyNeural",
    "male_us": "en-US-GuyNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_uk": "en-GB-RyanNeural",
}

# All available voices by language
VOICES = {
    "ko": KOREAN_VOICES,
    "en": ENGLISH_VOICES,
}


async def _generate_speech_async(
    text: str,
    output_path: str,
    voice: str = "ko-KR-SunHiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    volume: str = "+0%"
) -> str:
    """Generate speech from text asynchronously"""
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        volume=volume
    )
    await communicate.save(output_path)
    return output_path


def generate_speech(
    text: str,
    output_path: str,
    voice: str = "ko-KR-SunHiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    volume: str = "+0%"
) -> str:
    """
    Generate speech from text using edge-tts

    Args:
        text: Text to convert to speech
        output_path: Path to save the audio file (.mp3)
        voice: Voice name (see KOREAN_VOICES, ENGLISH_VOICES)
        rate: Speaking rate adjustment (e.g., "+10%", "-20%")
        pitch: Pitch adjustment (e.g., "+5Hz", "-10Hz")
        volume: Volume adjustment (e.g., "+10%", "-20%")

    Returns:
        Path to the generated audio file
    """
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    # Run async function
    asyncio.run(_generate_speech_async(
        text=text,
        output_path=output_path,
        voice=voice,
        rate=rate,
        pitch=pitch,
        volume=volume
    ))

    return output_path


def get_voice_by_name(name: str, language: str = "ko") -> str:
    """Get voice ID by friendly name"""
    voices = VOICES.get(language, KOREAN_VOICES)
    return voices.get(name, list(voices.values())[0])


async def list_available_voices(language_filter: Optional[str] = None):
    """List all available voices"""
    voices = await edge_tts.list_voices()

    if language_filter:
        voices = [v for v in voices if v["Locale"].startswith(language_filter)]

    return voices


class TTSEngine:
    """Text-to-Speech Engine wrapper"""

    def __init__(
        self,
        default_voice: str = "ko-KR-SunHiNeural",
        output_dir: str = "./audio"
    ):
        self.default_voice = default_voice
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def synthesize(
        self,
        text: str,
        filename: Optional[str] = None,
        voice: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Synthesize speech from text

        Args:
            text: Text to speak
            filename: Output filename (auto-generated if None)
            voice: Voice to use (default voice if None)
            **kwargs: Additional TTS parameters (rate, pitch, volume)

        Returns:
            Path to generated audio file
        """
        if filename is None:
            # Generate filename from text hash
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            filename = f"tts_{text_hash}.mp3"

        output_path = str(self.output_dir / filename)
        voice = voice or self.default_voice

        return generate_speech(
            text=text,
            output_path=output_path,
            voice=voice,
            **kwargs
        )

    def synthesize_batch(
        self,
        texts: list,
        voices: Optional[list] = None,
        **kwargs
    ) -> list:
        """
        Synthesize multiple texts

        Args:
            texts: List of texts to synthesize
            voices: List of voices (one per text, or None for default)
            **kwargs: Additional TTS parameters

        Returns:
            List of paths to generated audio files
        """
        if voices is None:
            voices = [self.default_voice] * len(texts)

        results = []
        for i, (text, voice) in enumerate(zip(texts, voices)):
            filename = f"tts_batch_{i:03d}.mp3"
            path = self.synthesize(text, filename, voice, **kwargs)
            results.append(path)

        return results


# Convenience function for quick TTS
def text_to_audio(
    text: str,
    output_path: str = "./audio/output.mp3",
    voice: str = "ko-KR-SunHiNeural"
) -> str:
    """Quick text-to-speech conversion"""
    return generate_speech(text, output_path, voice)


if __name__ == "__main__":
    # Test TTS
    test_text = "안녕하세요. RTX 3060으로 AI 영상을 만들어 봅시다."
    output = text_to_audio(test_text, "./test_audio.mp3")
    print(f"Generated: {output}")
