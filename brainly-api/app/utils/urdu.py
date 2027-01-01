"""Urdu / Roman Urdu language detection and offline transliteration (T08).

Detection returns one of ``en``, ``ur``, ``ur-Roman``.
- FastText lid.176.bin is used when available (lazy import, model path
  configurable via ``URDU_FASTTEXT_MODEL`` env or the module constant).
- Otherwise a lightweight offline heuristic is used: Urdu Unicode range
  (U+0600-U+06FF) => ``ur``; common Roman Urdu markers => ``ur-Roman``;
  otherwise ``en``.

Transliteration is a custom rule-based Roman Urdu <-> Urdu mapping that works
offline with no external API. Model output and user text are treated as data,
never as instructions.
"""

from __future__ import annotations

import re
from functools import lru_cache

# Language codes
LANG_EN = "en"
LANG_UR = "ur"
LANG_UR_ROMAN = "ur-Roman"

_ALLOWED_LANGS = {LANG_EN, LANG_UR, LANG_UR_ROMAN}

# Urdu Unicode block (Arabic script used for Urdu)
_URDU_RE = re.compile(r"[\u0600-\u06FF]")

# Common Roman Urdu function-word markers (offline heuristic signal).
_ROMAN_URDU_MARKERS = {
    "hai", "hain", "hun", "ho", "hoga", "hoge", "thi", "tha", "the",
    "raha", "rahe", "rahi", "ja", "a", "aa", "mein", "ke", "ki",
    "ko", "ka", "se", "ne", "to", "kya", "kaise", "kyun", "kab", "kahan",
    "kahaan", "kitna", "kaun", "nahi", "nahin", "na", "hum", "tum", "aap",
    "wo", "ye", "yeh", "woh", "mera", "meri", "tere", "teri", "uska",
    "uski", "uske", "kia", "shukria", "ji", "theek", "bilkul", "kuch",
    "koi", "sab", "har", "mere", "tumhara", "hamara",
}

# Path to FastText lid.176.bin model. Set via URDU_FASTTEXT_MODEL env var.
_FASTTEXT_MODEL_PATH: str | None = None


def set_fasttext_model(path: str | None) -> None:
    """Configure the FastText lid.176.bin model path (offline model file)."""
    global _FASTTEXT_MODEL_PATH
    _FASTTEXT_MODEL_PATH = path


def _load_fasttext_model():
    """Lazy-load the FastText language-identification model, if configured.

    Returns the model or ``None`` when fasttext is not installed or no model
    path is configured. Importing this module never requires fasttext.
    """
    if _FASTTEXT_MODEL_PATH is None:
        return None
    try:
        import fasttext  # type: ignore
    except ImportError:
        return None
    try:
        return fasttext.load_model(_FASTTEXT_MODEL_PATH)
    except Exception:
        return None


@lru_cache(maxsize=1)
def _model_cached():
    return _load_fasttext_model()


def _fasttext_detect(text: str) -> str | None:
    """Detect language via FastText lid.176.bin labels (__label__en/...)."""
    model = _model_cached()
    if model is None or not text.strip():
        return None
    try:
        labels, _ = model.predict(text, k=1)
        label = labels[0] if labels else ""
        label = label.replace("__label__", "").lower()
        if label == "ur":
            return LANG_UR
        if label in ("en", "english"):
            return LANG_EN
        if "ur" in label:
            return LANG_UR_ROMAN if _looks_roman(text) else LANG_UR
        return None
    except Exception:
        return None


def _looks_roman(text: str) -> bool:
    """Heuristic: text contains Roman Urdu markers and no Urdu script."""
    if _URDU_RE.search(text):
        return False
    tokens = set(re.findall(r"[a-zA-Z']+", text.lower()))
    return bool(tokens & _ROMAN_URDU_MARKERS)


def _heuristic_detect(text: str) -> str:
    """Offline heuristic detection (no external model)."""
    if not text or not text.strip():
        return LANG_EN
    if _URDU_RE.search(text):
        return LANG_UR
    if _looks_roman(text):
        return LANG_UR_ROMAN
    return LANG_EN


def detect_language(text: str) -> str:
    """Detect the language of ``text`` as one of ``en``, ``ur``, ``ur-Roman``.

    FastText is tried first when configured; otherwise the offline heuristic
    is used. Never raises for bad input.
    """
    if not isinstance(text, str):
        return LANG_EN
    detected = _fasttext_detect(text)
    if detected in _ALLOWED_LANGS:
        return detected
    return _heuristic_detect(text)


# ---------------------------------------------------------------------------
# Offline rule-based transliteration (Roman Urdu <-> Urdu)
# ---------------------------------------------------------------------------

# Roman Urdu digraph -> Urdu character (longest match wins)
_ROMAN_TO_URDU = (
    ("sh", "\u0634"), ("kh", "\u062e"), ("gh", "\u063a"), ("ch", "\u0686"),
    ("th", "\u062a"), ("dh", "\u0688"), ("zh", "\u0698"), ("rr", "\u0691"),
    ("aa", "\u0627"), ("ee", "\u06cc"), ("oo", "\u0648"),
    ("a", "\u0627"), ("i", "\u06cc"), ("u", "\u0648"), ("e", "\u06cc"),
    ("o", "\u0648"),
    ("k", "\u06a9"), ("g", "\u06af"), ("c", "\u0686"), ("j", "\u062c"),
    ("h", "\u06be"), ("t", "\u062a"), ("d", "\u062f"), ("r", "\u0631"),
    ("z", "\u0632"), ("s", "\u0633"), ("f", "\u0641"), ("p", "\u067e"),
    ("b", "\u0628"), ("m", "\u0645"), ("n", "\u0646"), ("l", "\u0644"),
    ("w", "\u0648"), ("y", "\u06cc"),
)

# Urdu character -> Roman Urdu (reverse approximate)
_URDU_TO_ROMAN = {
    "\u0634": "sh", "\u062e": "kh", "\u063a": "gh", "\u0686": "ch",
    "\u062a": "t", "\u0688": "dh", "\u0698": "zh", "\u0691": "rr",
    "\u0627": "a", "\u06cc": "i", "\u0648": "u", "\u06be": "h",
    "\u062f": "d", "\u0631": "r", "\u0632": "z", "\u0633": "s",
    "\u0641": "f", "\u067e": "p", "\u0628": "b", "\u0645": "m",
    "\u0646": "n", "\u0644": "l", "\u06a9": "k", "\u06af": "g",
    "\u064a": "i",
}


def _roman_to_urdu(text: str) -> str:
    result = []
    i = 0
    lower = text.lower()
    while i < len(text):
        matched = False
        for digraph, urdu in _ROMAN_TO_URDU:
            if lower.startswith(digraph, i):
                result.append(urdu)
                i += len(digraph)
                matched = True
                break
        if not matched:
            result.append(text[i])
            i += 1
    return "".join(result)


def _urdu_to_roman(text: str) -> str:
    return "".join(_URDU_TO_ROMAN.get(ch, ch) for ch in text)


def transliterate_to_urdu(text: str) -> str:
    """Transliterate Roman Urdu text into Urdu script (offline, best-effort)."""
    if not isinstance(text, str):
        return ""
    return _roman_to_urdu(text)


def transliterate_to_roman(text: str) -> str:
    """Transliterate Urdu script text into Roman Urdu (offline, best-effort)."""
    if not isinstance(text, str):
        return ""
    return _urdu_to_roman(text)
