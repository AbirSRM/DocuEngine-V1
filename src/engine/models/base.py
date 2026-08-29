from abc import ABC, abstractmethod
from typing import List
from PIL import Image


class BaseExtractor(ABC):
    """Abstract base class for all document extraction models."""

    @abstractmethod
    def load_model(self) -> None:
        """Initializes and loads the model into memory."""
        ...

    @abstractmethod
    def extract(self, images: List[Image.Image], system_prompt: str = "") -> str:
        """Runs extraction on a list of images (pages) and returns raw text."""
        ...
