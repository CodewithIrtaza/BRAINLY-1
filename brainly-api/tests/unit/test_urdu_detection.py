"""Unit tests for Urdu / Roman Urdu detection + transliteration (T08).

The accuracy test requires FastText + the lid.176.bin model
(``pip install fasttext>=0.9.3`` plus a model file) — it skips cleanly
until those are installed, per the package rule in AGENTS.md.
"""

import json
from pathlib import Path

import pytest

from app.utils.urdu import (
    LANG_EN,
    LANG_UR,
    LANG_UR_ROMAN,
    detect_language,
    transliterate_to_roman,
    transliterate_to_urdu,
)

FIXTURE = Path(__file__).resolve().parent.parent / "fixtures" / "urdu_samples.json"


def _load_samples():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_detect_returns_allowed_language():
    assert detect_language("hello how are you") in {LANG_EN, LANG_UR, LANG_UR_ROMAN}
    assert detect_language("") == LANG_EN


def test_detect_english():
    assert detect_language("hello how are you today") == LANG_EN
    assert detect_language("clinic hours and appointment booking") == LANG_EN


def test_detect_urdu_script():
    # Urdu Arabic-script text should be classed as ur (heuristic path).
    assert detect_language("\u062a\u0647\u06cc\u06a9 \u0647\u06cc") == LANG_UR
    assert detect_language("\u0634\u0643\u0631\u06cc\u0627") == LANG_UR


def test_detect_roman_urdu():
    assert detect_language("aap kaise hain") == LANG_UR_ROMAN
    assert detect_language("shukria ji") == LANG_UR_ROMAN


def test_detect_not_a_string():
    assert detect_language(None) == LANG_EN
    assert detect_language(123) == LANG_EN


def test_transliterate_roman_to_urdu_produces_urdu_script():
    out = transliterate_to_urdu("aap kaise hain")
    assert out  # never empty for non-empty input
    # Should contain at least some Urdu-script characters for mapped letters.
    assert any("\u0600" <= ch <= "\u06ff" for ch in out), out


def test_transliterate_urdu_to_roman():
    out = transliterate_to_roman("\u062a\u0647\u06cc\u06a9 \u0647\u06cc")
    assert out  # never empty
    assert isinstance(out, str)


def test_transliterate_round_trip_stable():
    # Transliterating Urdu -> Roman -> Urdu should be idempotent-ish (no crash,
    # never empty for non-empty input).
    roman = transliterate_to_roman("\u0634\u0643\u0631\u06cc\u0627")
    back = transliterate_to_urdu(roman)
    assert back


def test_accuracy_on_500_sample_fixture():
    """≥90% detection accuracy on the 500-sample fixture (TECH_DESIGN risk #5).

    Requires fasttext installed AND a lid.176.bin model path configured
    (``URDU_FASTTEXT_MODEL`` / ``set_fasttext_model``). Skips otherwise because
    the offline heuristic alone is not expected to reach 90% on real data.
    """
    fasttext = pytest.importorskip(
        "fasttext", reason="fasttext not installed; accuracy test requires it"
    )
    del fasttext  # import-only check

    from app.utils.urdu import _model_cached

    # Skip if no FastText model is configured (can't meaningfully measure).
    if _model_cached() is None:
        pytest.skip("No FastText lid.176.bin model configured")

    samples = _load_samples()
    assert len(samples) == 500

    correct = 0
    for s in samples:
        detected = detect_language(s["text"])
        if detected == s["lang"]:
            correct += 1

    accuracy = correct / len(samples)
    assert accuracy >= 0.90, f"accuracy {accuracy:.2%} < 90%"
