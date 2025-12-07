"""
Base class for portrait animators
"""
from abc import ABC, abstractmethod
from typing import Optional
from pathlib import Path


class BaseAnimator(ABC):
    """Abstract base class for portrait animation"""

    def __init__(
        self,
        device: str = "cuda",
        models_dir: str = "./models",
        use_fp16: bool = True
    ):
        self.device = device
        self.models_dir = Path(models_dir)
        self.use_fp16 = use_fp16
        self.model = None

    @abstractmethod
    def load_model(self):
        """Load the model"""
        pass

    @abstractmethod
    def animate(
        self,
        image_path: str,
        output_path: str,
        **kwargs
    ) -> str:
        """
        Animate a portrait image

        Args:
            image_path: Path to input image
            output_path: Path to save output video
            **kwargs: Additional animation parameters

        Returns:
            Path to generated video
        """
        pass

    def unload_model(self):
        """Unload model to free VRAM"""
        if self.model is not None:
            del self.model
            self.model = None
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    def __enter__(self):
        self.load_model()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.unload_model()
