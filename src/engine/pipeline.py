import structlog
from typing import Dict, Any
from src.engine.preprocessor.pdf_converter import PDFConverter
from src.engine.models.gemini_extractor import GeminiExtractor
from src.engine.postprocessor.normalizer import JapaneseNormalizer
from src.schemas.invoice import InvoiceSchema

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are an expert Japanese Document AI. Your task is to extract information from the provided invoice image.
You MUST output ONLY a valid JSON object matching the following structure. Do not include any other text, markdown formatting, or explanations.
{
  "vendor_name": "String, name of the issuer",
  "invoice_date": "String, date of the invoice (extract exactly as written, e.g. 令和5年10月1日)",
  "tax_registration_number": "String, starts with T followed by 13 digits, if present",
  "total_amount": Float,
  "total_tax_amount": Float or null,
  "line_items": [
    {
      "description": "String",
      "quantity": Float,
      "unit_price": Float,
      "amount": Float
    }
  ]
}
"""

def get_system_prompt(target_language: str = "Japanese") -> str:
    return SYSTEM_PROMPT + f"\nCRITICAL INSTRUCTION: Translate all extracted string values (like vendor_name and line_item descriptions) into {target_language}. Do not translate tax registration numbers or dates."

class DocumentPipeline:
    def __init__(self):
        self.preprocessor = PDFConverter(dpi=300)
        self.extractor = GeminiExtractor()
        
    def process(self, file_path: str, target_language: str = "Japanese") -> Dict[Any, Any]:
        logger.info("pipeline_started", file_path=file_path, target_language=target_language)
        
        # 1. Preprocess: rasterize to images
        images = self.preprocessor.convert_to_images(file_path)
        if not images:
            raise ValueError("Failed to extract any images from the document.")

        # 2. Extract text using VLM
        prompt = get_system_prompt(target_language)
        raw_output = self.extractor.extract(images, system_prompt=prompt)
        
        # 3. Postprocess: Strip Markdown and Parse JSON
        extracted_data = JapaneseNormalizer.extract_json_from_llm_output(raw_output)
        
        # 4. Normalize Japanese Specifics
        if "invoice_date" in extracted_data and extracted_data["invoice_date"]:
            extracted_data["invoice_date"] = JapaneseNormalizer.parse_japanese_date(extracted_data["invoice_date"])
            
        if "tax_registration_number" in extracted_data and extracted_data["tax_registration_number"]:
            extracted_data["tax_registration_number"] = JapaneseNormalizer.validate_tax_id(extracted_data["tax_registration_number"])
            
        # Optional: Normalize all strings (full-width to half-width for alphanumeric, etc.)
        if "vendor_name" in extracted_data and extracted_data["vendor_name"]:
            extracted_data["vendor_name"] = JapaneseNormalizer.normalize_text(extracted_data["vendor_name"])
            
        # 5. Validate with Pydantic
        validated_data = InvoiceSchema(**extracted_data).model_dump()
        
        logger.info("pipeline_completed_successfully")
        return validated_data
