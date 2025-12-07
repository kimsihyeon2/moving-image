"""
Hallo2 Animator - Audio-driven Portrait Animation
Optimized for RTX 3060 12GB

Hallo2 generates talking head videos from a single portrait image and audio.
It's particularly good for lip-sync and natural head movements.
"""
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional
import shutil

from .base import BaseAnimator


class Hallo2Animator(BaseAnimator):
    """
    Hallo2 wrapper for audio-driven portrait animation

    This animator takes an image and audio file, generating a video
    where the person appears to speak the audio with natural movements.
    """

    REPO_URL = "https://github.com/fudan-generative-vision/hallo2.git"
    MODEL_REPO = "fudan-generative-ai/hallo2"

    def __init__(
        self,
        device: str = "cuda",
        models_dir: str = "./models",
        use_fp16: bool = True,
        hallo2_dir: Optional[str] = None
    ):
        super().__init__(device, models_dir, use_fp16)
        self.hallo2_dir = Path(hallo2_dir) if hallo2_dir else self.models_dir / "hallo2"
        self.pretrained_dir = self.hallo2_dir / "pretrained_models"

    def is_installed(self) -> bool:
        """Check if Hallo2 is installed"""
        return (
            self.hallo2_dir.exists() and
            (self.hallo2_dir / "scripts" / "inference.py").exists()
        )

    def download_models(self):
        """Download pretrained models from HuggingFace"""
        print("Downloading Hallo2 pretrained models...")
        self.pretrained_dir.mkdir(parents=True, exist_ok=True)

        try:
            from huggingface_hub import snapshot_download
            snapshot_download(
                repo_id=self.MODEL_REPO,
                local_dir=str(self.pretrained_dir),
                local_dir_use_symlinks=False
            )
            print("Models downloaded successfully!")
        except Exception as e:
            print(f"Error downloading models: {e}")
            print("Please manually download from: https://huggingface.co/fudan-generative-ai/hallo2")
            raise

    def install(self):
        """Install Hallo2 repository and dependencies"""
        if self.is_installed():
            print("Hallo2 is already installed")
            return

        print("Installing Hallo2...")

        # Clone repository
        if not self.hallo2_dir.exists():
            subprocess.run(
                ["git", "clone", self.REPO_URL, str(self.hallo2_dir)],
                check=True
            )

        # Install dependencies
        req_file = self.hallo2_dir / "requirements.txt"
        if req_file.exists():
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(req_file)],
                check=True
            )

        # Download models
        self.download_models()

        print("Hallo2 installation complete!")

    def load_model(self):
        """Load Hallo2 model (lazy loading - model loaded during inference)"""
        if not self.is_installed():
            self.install()
        print("Hallo2 ready for inference")

    def animate(
        self,
        image_path: str,
        output_path: str,
        audio_path: str,
        pose_weight: float = 1.0,
        face_weight: float = 1.0,
        lip_weight: float = 1.0,
        face_expand_ratio: float = 1.2,
        **kwargs
    ) -> str:
        """
        Animate portrait with audio

        Args:
            image_path: Path to portrait image
            output_path: Path for output video
            audio_path: Path to audio file (WAV format recommended)
            pose_weight: Weight for pose control
            face_weight: Weight for face expression
            lip_weight: Weight for lip sync
            face_expand_ratio: Face crop expansion ratio

        Returns:
            Path to generated video
        """
        if not self.is_installed():
            self.install()

        # Ensure paths are absolute
        image_path = str(Path(image_path).resolve())
        audio_path = str(Path(audio_path).resolve())
        output_path = str(Path(output_path).resolve())

        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Build inference command
        inference_script = self.hallo2_dir / "scripts" / "inference.py"
        config_file = self.hallo2_dir / "configs" / "inference" / "default.yaml"

        cmd = [
            sys.executable, str(inference_script),
            "--config", str(config_file),
            "--source_image", image_path,
            "--driving_audio", audio_path,
            "--output", output_path,
            "--pose_weight", str(pose_weight),
            "--face_weight", str(face_weight),
            "--lip_weight", str(lip_weight),
            "--face_expand_ratio", str(face_expand_ratio),
        ]

        # Add FP16 flag for RTX 3060 optimization
        if self.use_fp16:
            cmd.append("--fp16")

        # Run inference
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = "0"

        print(f"Running Hallo2 inference...")
        print(f"  Image: {image_path}")
        print(f"  Audio: {audio_path}")
        print(f"  Output: {output_path}")

        try:
            result = subprocess.run(
                cmd,
                cwd=str(self.hallo2_dir),
                env=env,
                check=True,
                capture_output=True,
                text=True
            )
            print("Hallo2 inference complete!")
        except subprocess.CalledProcessError as e:
            print(f"Hallo2 inference failed: {e.stderr}")
            raise

        return output_path


class Hallo2AnimatorSimplified(BaseAnimator):
    """
    Simplified Hallo2-style animator using available libraries

    This is a fallback that uses more accessible libraries
    when full Hallo2 installation is not possible.
    """

    def __init__(
        self,
        device: str = "cuda",
        models_dir: str = "./models",
        use_fp16: bool = True
    ):
        super().__init__(device, models_dir, use_fp16)
        self.wav2lip_dir = self.models_dir / "wav2lip"

    def load_model(self):
        """Initialize the simplified pipeline"""
        print("Loading simplified audio-driven animator...")
        # This would use a simpler approach with available libraries

    def animate(
        self,
        image_path: str,
        output_path: str,
        audio_path: str,
        **kwargs
    ) -> str:
        """
        Animate using simplified pipeline

        Falls back to basic lip-sync if Hallo2 is not available.
        """
        # For now, create a static video with audio as fallback
        from ..video_utils import create_video_from_image, add_audio_to_video
        import tempfile

        # Create temp video from image
        temp_video = tempfile.mktemp(suffix=".mp4")
        create_video_from_image(image_path, temp_video)

        # Add audio
        add_audio_to_video(temp_video, audio_path, output_path, replace_audio=True)

        # Clean up
        if os.path.exists(temp_video):
            os.unlink(temp_video)

        return output_path
