import structlog
from google import genai
from google.genai import types
from typing import List
from PIL import Image
import io
from .base import BaseExtractor
from ...core.config import settings

logger = structlog.get_logger(__name__)

class GeminiExtractor(BaseExtractor):
    def __init__(self) -> None:
        self.model_name: str = settings.GEMINI_MODEL
        self.api_key: str = settings.GEMINI_API_KEY

        if not self.api_key:
            logger.error("gemini_api_key_missing")
            raise ValueError("GEMINI_API_KEY is missing from configuration.")

        self.client = genai.Client(api_key=self.api_key)

    def load_model(self) -> None:
        pass

    def _pil_to_part(self, image: Image.Image) -> types.Part:
        """Convert a PIL image to a google.genai Part."""
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        buf.seek(0)
        return types.Part.from_bytes(data=buf.read(), mime_type="image/png")

    def extract(self, images: List[Image.Image], system_prompt: str = "") -> str:
        if not images:
            raise ValueError("No images provided for extraction.")

        logger.info("running_gemini_inference", num_images=len(images))

        parts: list = [self._pil_to_part(img) for img in images]
        parts.append(system_prompt)

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=parts,
        )

        output_text = response.text or ""
        logger.info("gemini_inference_complete", output_length=len(output_text))
        return output_text
