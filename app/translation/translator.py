"""
Multilingual Translation Service for Indian Citizen Legal Rights Assistant.

Uses Google Gemini API for high-quality translation across all 22 Scheduled
Indian languages + English. Gemini handles Indic scripts natively and
preserves legal terminology, section numbers, and formatting far better
than generic machine-translation APIs.

Fallback: if Gemini translation fails, the original English text is returned
so the pipeline never breaks.
"""

import os
import httpx
from typing import Optional
from app.config.settings import settings


# ── Supported languages: ISO 639-1/3 code → display name ──────────────────
SUPPORTED_LANGUAGES = {
    "en": "English",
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


def _get_api_key() -> str:
    return settings.LLM_API_KEY or os.getenv("LLM_API_KEY") or os.getenv("GEMINI_API_KEY", "")


def _get_model() -> str:
    return settings.LLM_MODEL or os.getenv("LLM_MODEL") or "gemini-3.5-flash"


def _lang_name(code: str) -> str:
    """Return the human-readable language name for a code."""
    return SUPPORTED_LANGUAGES.get(code, code)


def detect_language(text: str) -> str:
    """
    Detect the language of the input text using Gemini.
    Returns an ISO 639-1/3 code from SUPPORTED_LANGUAGES, or 'en' on failure.
    """
    api_key = _get_api_key()
    if not api_key:
        return "en"

    model = _get_model().replace("models/", "")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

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
        "generationConfig": {
            "temperature": 0.0,
            "maxOutputTokens": 10
        }
    }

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
                        # Validate against our supported list
                        if detected in SUPPORTED_LANGUAGES:
                            return detected
    except Exception as e:
        print(f"[Translation] Language detection failed: {e}")

    return "en"


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """
    Translate text between any two supported languages using Gemini.
    Preserves legal section numbers, statute names, markdown formatting,
    and emoji markers.

    Returns the original text on failure (never breaks the pipeline).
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
    model = _get_model().replace("models/", "")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    payload = {
        "contents": [{
            "role": "user",
            "parts": [{
                "text": (
                    f"Translate the following text from {source_name} to {target_name}.\n\n"
                    f"RULES:\n"
                    f"- Preserve ALL markdown formatting (###, **, >, -, numbered lists).\n"
                    f"- Preserve ALL emoji markers (🛑, 📜, 🗣️, 🛡️, ⚠️, 📞, ⚖️, ✅, 🚨, etc.).\n"
                    f"- Preserve ALL Indian legal section numbers and Act names in their original form "
                    f"(e.g. 'Section 130 of Motor Vehicles Act, 1988' should stay as-is or be transliterated, NOT translated).\n"
                    f"- Preserve phone numbers, URLs, and helpline numbers exactly.\n"
                    f"- Output ONLY the translated text, nothing else.\n\n"
                    f"Text to translate:\n{text}"
                )
            }]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 4000
        }
    }

    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        translated = parts[0].get("text", "").strip()
                        if translated:
                            return translated
            else:
                print(f"[Translation] Gemini API returned status {resp.status_code}")
    except Exception as e:
        print(f"[Translation] Translation failed ({source_name} → {target_name}): {e}")

    return text


def translate_to_english(text: str, source_lang: str) -> str:
    """Convenience: translate any supported language → English."""
    return translate_text(text, source_lang, "en")


def translate_from_english(text: str, target_lang: str) -> str:
    """Convenience: translate English → any supported language."""
    return translate_text(text, "en", target_lang)
