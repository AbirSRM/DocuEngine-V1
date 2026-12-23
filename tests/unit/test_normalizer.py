import pytest

from src.engine.postprocessor.normalizer import JapaneseNormalizer as N


@pytest.mark.parametrize("raw, expected", [
    ("令和5年10月1日", "2023-10-01"),
    ("R5.10.1", "2023-10-01"),
    ("令和元年5月1日", "2019-05-01"),
    ("平成30年4月2日", "2018-04-02"),
    ("大正10年1月1日", "1921-01-01"),
    ("2023年10月1日", "2023-10-01"),
    ("２０２３年１０月１日", "2023-10-01"),
    ("2023/1/5", "2023-01-05"),
    ("not a date", "not a date"),
])
def test_parse_japanese_date(raw, expected):
    assert N.parse_japanese_date(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("T1234567890123", "T1234567890123"),
    ("1234567890123", "T1234567890123"),
    ("Ｔ1234-5678-90123", "T1234567890123"),
    ("T123", None),
    ("", None),
])
def test_validate_tax_id(raw, expected):
    assert N.validate_tax_id(raw) == expected


@pytest.mark.parametrize("raw", [
    '{"a": 1}',
    '```json\n{"a": 1}\n```',
    'Here is the result: {"a": 1} Thanks!',
])
def test_extract_json(raw):
    assert N.extract_json_from_llm_output(raw) == {"a": 1}


def test_extract_json_rejects_non_json():
    with pytest.raises(ValueError):
        N.extract_json_from_llm_output("Sorry, I cannot read this invoice.")
