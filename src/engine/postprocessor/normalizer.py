import re
import unicodedata
import json
import structlog
from typing import Dict, Any, Optional

logger = structlog.get_logger(__name__)

class JapaneseNormalizer:
    ERA_MAP = {
        "令和": 2018,
        "平成": 1988,
        "昭和": 1925,
        "大正": 1911,
        "明治": 1867
    }

    @staticmethod
    def normalize_text(text: str) -> str:
        """Convert full-width chars to half-width and normalize unicode."""
        return unicodedata.normalize('NFKC', text)

    @staticmethod
    def parse_japanese_date(date_str: str) -> str:
        """Convert Japanese era dates to ISO-8601 (YYYY-MM-DD)."""
        date_str = JapaneseNormalizer.normalize_text(date_str)
        # Attempt to match e.g. 令和5年10月1日 or R5.10.1
        era_match = re.search(r'(令和|平成|昭和|大正|明治|R|H|S|T|M)(\d+|元)[年\.](\d+)[月\.](\d+)[日]?', date_str)
        if era_match:
            era = era_match.group(1)
            year_val = era_match.group(2)
            month = int(era_match.group(3))
            day = int(era_match.group(4))
            
            if year_val == "元":
                year_offset = 1
            else:
                year_offset = int(year_val)

            base_year = 0
            if era in ["令和", "R"]: base_year = 2018
            elif era in ["平成", "H"]: base_year = 1988
            elif era in ["昭和", "S"]: base_year = 1925
            elif era in ["大正", "T"]: base_year = 1911
            elif era in ["明治", "M"]: base_year = 1867
            
            if base_year > 0:
                gregorian_year = base_year + year_offset
                return f"{gregorian_year:04d}-{month:02d}-{day:02d}"
        
        # Gregorian dates: 2023年10月1日, 2023/10/1, 2023-10-01, 2023.10.1
        iso_match = re.search(r'(\d{4})\s*[年/\.-]\s*(\d{1,2})\s*[月/\.-]\s*(\d{1,2})', date_str)
        if iso_match:
            return f"{int(iso_match.group(1)):04d}-{int(iso_match.group(2)):02d}-{int(iso_match.group(3)):02d}"

        return date_str

    @staticmethod
    def validate_tax_id(tax_id: str) -> Optional[str]:
        """Validates and formats Japanese Qualified Invoice ID (T + 13 digits)."""
        if not tax_id:
            return None
        tax_id = JapaneseNormalizer.normalize_text(tax_id).upper().replace(" ", "").replace("-", "")
        if re.match(r'^T\d{13}$', tax_id):
            return tax_id
        # If it's just 13 digits, prepend T
        if re.match(r'^\d{13}$', tax_id):
            return f"T{tax_id}"
        return None

    @staticmethod
    def extract_json_from_llm_output(output: str) -> Dict[Any, Any]:
        """Strips Markdown JSON wrappers that LLMs sometimes generate."""
        try:
            # Try parsing directly first
            return json.loads(output)
        except json.JSONDecodeError:
            pass
            
        # Strip markdown like ```json ... ```
        pattern = r"```(?:json)?\s*(.*?)\s*```"
        match = re.search(pattern, output, re.DOTALL | re.IGNORECASE)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError as e:
                logger.error("json_decode_error", error=str(e), text=match.group(1))
                raise ValueError("Failed to parse extracted JSON from markdown blocks.")
                
        # Last resort: find the first { and last }
        start = output.find('{')
        end = output.rfind('}')
        if start != -1 and end != -1:
            try:
                return json.loads(output[start:end+1])
            except json.JSONDecodeError as e:
                logger.error("json_decode_error", error=str(e), text=output[start:end+1])
        
        raise ValueError("No valid JSON found in model output.")
