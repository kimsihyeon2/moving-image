"""
LivePortrait Animator - Motion Transfer Portrait Animation
Optimized for RTX 3060 12GB (requires ~6GB VRAM)

LivePortrait transfers motion from a driving video to a source portrait.
Great for reenacting expressions and head movements.
"""
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional

from .base import BaseAnimator


class LivePortraitAnimator(BaseAnimator):
    """
    LivePortrait wrapper for motion transfer animation

    This animator takes a source portrait and a driving video,
    transferring the motion from the video to the portrait.
    """

    REPO_URL = "https://github.com/KwaiVGI/LivePortrait.git"

    def __init__(
        self,
        device: str = "cuda",
        models_dir: str = "./models",
        use_fp16: bool = True,
        liveportrait_dir: Optional[str] = None
    ):
        super().__init__(device, models_dir, use_fp16)
        self.liveportrait_dir = Path(liveportrait_dir) if liveportrait_dir else self.models_dir / "LivePortrait"
        self.pretrained_dir = self.liveportrait_dir / "pretrained_weights"

    def is_installed(self) -> bool:
        """Check if LivePortrait is installed"""
        return (
            self.liveportrait_dir.exists() and
            (self.liveportrait_dir / "inference.py").exists()
        )

    def download_models(self):
        """Download pretrained models"""
        print("Downloading LivePortrait pretrained models...")
        self.pretrained_dir.mkdir(parents=True, exist_ok=True)

        try:
            from huggingface_hub import snapshot_download

            # Download appearance feature extractor
            snapshot_download(
                repo_id="KwaiVGI/LivePortrait",
                local_dir=str(self.pretrained_dir),
                local_dir_use_symlinks=False
            )
            print("Models downloaded successfully!")
        except Exception as e:
            print(f"Note: Auto-download failed ({e})")
            print("Models will be downloaded automatically on first run")

    def install(self):
        """Install LivePortrait repository and dependencies"""
        if self.is_installed():
            print("LivePortrait is already installed")
            return

        print("Installing LivePortrait...")

        # Clone repository
        if not self.liveportrait_dir.exists():
            subprocess.run(
                ["git", "clone", self.REPO_URL, str(self.liveportrait_dir)],
                check=True
            )

        # Install dependencies
        req_file = self.liveportrait_dir / "requirements.txt"
        if req_file.exists():
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(req_file)],
                check=True
            )

        print("LivePortrait installation complete!")

    def load_model(self):
        """Load LivePortrait model"""
        if not self.is_installed():
            self.install()
        print("LivePortrait ready for inference")

    def animate(
        self,
        image_path: str,
        output_path: str,
        driving_video: Optional[str] = None,
        driving_info: Optional[dict] = None,
        relative_motion: bool = True,
        paste_back: bool = True,
        **kwargs
    ) -> str:
        """
        Animate portrait with motion transfer

        Args:
            image_path: Path to source portrait image
            output_path: Path for output video
            driving_video: Path to driving video (provides motion)
            driving_info: Optional pre-extracted driving information
            relative_motion: Use relative motion (recommended)
            paste_back: Paste animated face back to original

        Returns:
            Path to generated video
        """
        if not self.is_installed():
            self.install()

        # Ensure paths are absolute
        image_path = str(Path(image_path).resolve())
        output_path = str(Path(output_path).resolve())

        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Build inference command
        inference_script = self.liveportrait_dir / "inference.py"

        cmd = [
            sys.executable, str(inference_script),
            "--source", image_path,
            "--output", output_path,
        ]

        if driving_video:
            driving_video = str(Path(driving_video).resolve())
            cmd.extend(["--driving", driving_video])

        if relative_motion:
            cmd.append("--relative")

        if paste_back:
            cmd.append("--paste_back")

        # Run inference
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = "0"

        print(f"Running LivePortrait inference...")
        print(f"  Source: {image_path}")
        if driving_video:
            print(f"  Driving: {driving_video}")
        print(f"  Output: {output_path}")

        try:
            result = subprocess.run(
                cmd,
                cwd=str(self.liveportrait_dir),
                env=env,
                check=True,
                capture_output=True,
                text=True
            )
            print("LivePortrait inference complete!")
        except subprocess.CalledProcessError as e:
            print(f"LivePortrait inference failed: {e.stderr}")
            raise

        return output_path

    def animate_with_expression(
        self,
        image_path: str,
        output_path: str,
        expression: str = "smile",
        intensity: float = 1.0,
        duration: float = 3.0,
        **kwargs
    ) -> str:
        """
        Animate portrait with predefined expression

        Args:
            image_path: Path to source portrait
            output_path: Path for output video
            expression: Expression type (smile, surprised, sad, etc.)
            intensity: Expression intensity (0.0-1.0)
            duration: Animation duration in seconds

        Returns:
            Path to generated video
        """
        # This would use LivePortrait's expression control features
        # For now, falls back to basic animation
        return self.animate(image_path, output_path, **kwargs)


# Predefined driving expressions/motions
PRESET_MOTIONS = {
    "nod": "assets/driving/nod.mp4",
    "shake": "assets/driving/shake.mp4",
    "smile": "assets/driving/smile.mp4",
    "talk": "assets/driving/talk.mp4",
    "blink": "assets/driving/blink.mp4",
}


def get_preset_motion(name: str, liveportrait_dir: str = "./models/LivePortrait") -> Optional[str]:
    """Get path to preset motion video"""
    if name in PRESET_MOTIONS:
        path = Path(liveportrait_dir) / PRESET_MOTIONS[name]
        if path.exists():
            return str(path)
    return None
