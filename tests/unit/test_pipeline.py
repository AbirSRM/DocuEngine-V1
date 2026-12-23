"""Runs the pipeline with a fake model, so no API key or network is needed."""
import json

import pytest
from PIL import Image
from pydantic import ValidationError

from src.engine import pipeline as pipeline_module


@pytest.fixture
def run(monkeypatch, tmp_path):
    def _run(model_output: str):
        class FakeExtractor:
            def extract(self, images, system_prompt=""):
                assert len(images) == 1
                return model_output

        monkeypatch.setattr(pipeline_module, "GeminiExtractor", FakeExtractor)
        path = tmp_path / "invoice.png"
        Image.new("RGB", (20, 20), "white").save(path)
        return pipeline_module.DocumentPipeline().process(str(path), "English")
    return _run


def test_valid_output_is_normalized(run):
    result = run("```json\n" + json.dumps({
        "vendor_name": "ＡＢＣ Trading",
        "invoice_date": "令和5年10月1日",
        "tax_registration_number": "1234567890123",
        "total_amount": 1100,
        "line_items": [{"description": "Paper", "quantity": 2, "unit_price": 500, "amount": 1000}],
    }) + "\n```")
    assert result["vendor_name"] == "ABC Trading"
    assert result["invoice_date"] == "2023-10-01"
    assert result["tax_registration_number"] == "T1234567890123"
    assert result["line_items"][0]["amount"] == 1000


def test_missing_total_is_rejected(run):
    with pytest.raises(ValidationError):
        run('{"vendor_name": "ABC", "invoice_date": "2023-10-01"}')
