"""
Multilingual Translation Service for Indian Citizen Legal Rights Assistant.

Uses Google Gemini API with a multi-model fallback chain for reliable,
high-quality translation across all 22 Scheduled Indian languages + English.
"""

import os
import httpx
from langdetect import detect, DetectorFactory
from app.config.settings import settings

DetectorFactory.seed = 0

# Supported languages: ISO 639-1/3 code -> display name
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hinglish": "Hinglish",
    "as": "Assamese",
    "bn": "Bengali",
    "brx": "Bodo",
    "doi": "Dogri",
    "gu": "Gujarati",
    "hi": "Hindi",
    "kn": "Kannada",
    "ks": "Kashmiri",
    "kok": "Konkani",
    "mai": "Maithili",
    "ml": "Malayalam",
    "mni": "Manipuri (Meitei)",
    "mr": "Marathi",
    "ne": "Nepali",
    "or": "Odia",
    "pa": "Punjabi",
    "sa": "Sanskrit",
    "sat": "Santali",
    "sd": "Sindhi",
    "ta": "Tamil",
    "te": "Telugu",
    "ur": "Urdu",
}

FALLBACK_MODELS = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-3.1-flash-lite",
]
_working_model: str | None = None


def _get_api_key() -> str:
    return settings.LLM_API_KEY or os.getenv("LLM_API_KEY") or os.getenv("GEMINI_API_KEY", "")


def _get_models_to_try() -> list[str]:
    primary = (settings.LLM_MODEL or os.getenv("LLM_MODEL") or "gemini-3.5-flash").replace("models/", "")
    models = []
    if _working_model:
        models.append(_working_model)
    if primary not in models:
        models.append(primary)
    for m in FALLBACK_MODELS:
        if m not in models:
            models.append(m)
    return models


def _lang_name(code: str) -> str:
    return SUPPORTED_LANGUAGES.get(code, code)


def detect_language(text: str) -> str:
    """
    Detect the language of the input text.
    Uses fast offline langdetect first for ASCII/common scripts, and falls back
    to Gemini with model fallback for Indic scripts if needed.
    """
    if not text or not text.strip():
        return "en"

    # Fast local detection
    try:
        local_lang = detect(text)
        if local_lang in SUPPORTED_LANGUAGES:
            return local_lang
    except Exception:
        pass

    # If pure ASCII, default to English without spending an API call
    if text.isascii():
        return "en"

    api_key = _get_api_key()
    if not api_key:
        return "en"

    lang_list = ", ".join(f"{code} ({name})" for code, name in SUPPORTED_LANGUAGES.items())
    payload = {
        "contents": [{
            "role": "user",
            "parts": [{
                "text": (
                    f"Detect the language of the following text and reply with ONLY the ISO language code "
                    f"from this list: {lang_list}. "
                    f"Reply with ONLY the code, nothing else.\n\n"
                    f"Text: \"{text}\""
                )
            }]
        }],
        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 10}
    }

    for model_name in _get_models_to_try():
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            detected = parts[0].get("text", "").strip().lower().strip('"').strip("'")
                            if detected in SUPPORTED_LANGUAGES:
                                return detected
        except Exception as e:
            print(f"[Translation] Language detection on {model_name} failed: {e}")

    return "en"


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """
    Translate text between any two supported languages using Gemini with
    automatic model fallback so timeouts never drop translations.
    """
    if not text or not text.strip():
        return text
    if source_lang == target_lang:
        return text

    api_key = _get_api_key()
    if not api_key:
        print("[Translation] No API key available; returning original text.")
        return text

    source_name = _lang_name(source_lang)
    target_name = _lang_name(target_lang)

    hinglish_note = ""
    if target_lang == "hinglish":
        target_name = "Hinglish (natural conversational Hindi written in Roman/English alphabet)"
        hinglish_note = (
            "- For Hinglish: Write conversational Hindi using ONLY English/Roman letters "
            "(for example: 'Haan, Indian law ke mutabik traffic police aapse driving licence maang sakti hai'). "
            "Do NOT use Devanagari script.\n"
        )

    payload = {
        "contents": [{
            "role": "user",
            "parts": [{
                "text": (
                    f"Translate the following legal assistant text from {source_name} to {target_name}.\n\n"
                    f"STRICT RULES:\n"
                    f"- Translate ALL prose, headings, steps, and dialogue into natural, clear {target_name}.\n"
                    f"{hinglish_note}"
                    f"- Preserve ALL markdown formatting (###, **, >, -, numbered lists).\n"
                    f"- Preserve ALL emoji markers (🛑, 📜, 🗣️, 🛡️, ⚠️, 📞, ⚖️, ✅, 🚨) at the exact start of headings and lines.\n"
                    f"- Preserve Indian legal section numbers and Act names clearly (e.g. Section 130, Motor Vehicles Act, 1988).\n"
                    f"- Preserve phone numbers (112, 1930, 1064, 1915) and URLs exactly.\n"
                    f"- Output ONLY the translated text, nothing else.\n\n"
                    f"Text to translate:\n{text}"
                )
            }]
        }],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 4000}
    }

    global _working_model
    for model_name in _get_models_to_try():
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        try:
            with httpx.Client(timeout=12.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            translated = parts[0].get("text", "").strip()
                            if translated:
                                _working_model = model_name
                                return translated
                else:
                    print(f"[Translation] Model {model_name} returned status {resp.status_code}, trying next...")
        except Exception as e:
            print(f"[Translation] Model {model_name} failed ({source_name} -> {target_name}): {e}, trying next...")

    return text


def translate_to_english(text: str, source_lang: str) -> str:
    return translate_text(text, source_lang, "en")


def translate_from_english(text: str, target_lang: str) -> str:
    return translate_text(text, "en", target_lang)
