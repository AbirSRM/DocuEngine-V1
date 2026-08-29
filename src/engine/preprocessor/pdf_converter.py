import fitz  # PyMuPDF
from PIL import Image
import structlog
from typing import List

logger = structlog.get_logger(__name__)


class PDFConverter:
    """Rasterizes PDF pages or loads images to PIL Image objects at a given DPI."""

    def __init__(self, dpi: int = 300) -> None:
        self.dpi = dpi
        self.zoom = dpi / 72.0  # 72 is the standard PDF DPI
        self.mat = fitz.Matrix(self.zoom, self.zoom)

    def convert_to_images(self, file_path: str) -> List[Image.Image]:
        """Converts a PDF or image file to a list of PIL Images."""
        images: List[Image.Image] = []
        file_ext = file_path.rsplit(".", 1)[-1].lower()

        if file_ext in ("png", "jpg", "jpeg"):
            logger.info("converting_image", file_path=file_path)
            img = Image.open(file_path).convert("RGB")
            images.append(img)
            return images

        if file_ext == "pdf":
            logger.info("rasterizing_pdf", file_path=file_path, dpi=self.dpi)
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                pix = page.get_pixmap(matrix=self.mat, alpha=False)
                img = Image.frombytes(
                    "RGB",
                    (pix.width, pix.height),
                    pix.samples,
                )
                images.append(img)
            doc.close()
            return images

        raise ValueError(f"Unsupported file format: {file_ext}")
