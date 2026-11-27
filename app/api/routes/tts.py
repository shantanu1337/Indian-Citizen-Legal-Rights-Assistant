"""
Neural Text-to-Speech (TTS) endpoint using Microsoft Edge Neural Voices.
Provides natural, studio-quality human voices across Indian languages.
"""

import re
import edge_tts
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Optional

router = APIRouter(prefix="/tts", tags=["Text-to-Speech"])

# Map ISO language codes to natural Indian Neural voices
VOICE_MAP = {
    "en": "en-IN-NeerjaExpressiveNeural",
    "hinglish": "en-IN-NeerjaExpressiveNeural",
    "hi": "hi-IN-SwaraNeural",
    "mr": "mr-IN-AarohiNeural",
    "bn": "bn-IN-TanishaaNeural",
    "as": "bn-IN-TanishaaNeural",
    "mni": "bn-IN-TanishaaNeural",
    "gu": "gu-IN-DhwaniNeural",
    "ta": "ta-IN-PallaviNeural",
    "te": "te-IN-ShrutiNeural",
    "kn": "kn-IN-SapnaNeural",
    "ml": "ml-IN-SobhanaNeural",
    "ur": "ur-IN-GulNeural",
    "ks": "ur-IN-GulNeural",
    "sd": "ur-IN-GulNeural",
    "ne": "ne-NP-HemkalaNeural",
    # Devanagari-script languages
    "sa": "hi-IN-SwaraNeural",
    "kok": "hi-IN-SwaraNeural",
    "mai": "hi-IN-SwaraNeural",
    "doi": "hi-IN-SwaraNeural",
    "brx": "hi-IN-SwaraNeural",
    "sat": "hi-IN-SwaraNeural",
}


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=8000)
    language: Optional[str] = Field("en")


def _clean_for_speech(raw: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw)
    text = re.sub(r"https?://\S+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_`~>|\"“”]", "", text)
    text = re.sub(r"^\s*[-•]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*/\s*", ", ", text)
    # Strip emojis & pictographs
    text = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE00-\uFE0F\u200D]", "", text)
    text = re.sub(r"\n+", ". ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def _pick_voice(text: str, language: Optional[str]) -> str:
    lang = (language or "en").strip().lower()

    # If user explicitly picked a non-English language with a dedicated voice, honour it
    # (important for Marathi vs Hindi since both use Devanagari)
    if lang != "en" and lang in VOICE_MAP:
        return VOICE_MAP[lang]

    # Otherwise detect from script (handles auto-detected responses when dropdown is English)
    if re.search(r"[\u0900-\u097F]", text):
        return VOICE_MAP["hi"]
    if re.search(r"[\u0980-\u09FF]", text):
        return VOICE_MAP["bn"]
    if re.search(r"[\u0A80-\u0AFF]", text):
        return VOICE_MAP["gu"]
    if re.search(r"[\u0B80-\u0BFF]", text):
        return VOICE_MAP["ta"]
    if re.search(r"[\u0C00-\u0C7F]", text):
        return VOICE_MAP["te"]
    if re.search(r"[\u0C80-\u0CFF]", text):
        return VOICE_MAP["kn"]
    if re.search(r"[\u0D00-\u0D7F]", text):
        return VOICE_MAP["ml"]
    if re.search(r"[\u0600-\u06FF]", text):
        return VOICE_MAP["ur"]

    return VOICE_MAP.get(lang, VOICE_MAP["en"])


@router.post("")
async def synthesize_speech(req: TTSRequest):
    clean_text = _clean_for_speech(req.text)
    if not clean_text:
        raise HTTPException(status_code=400, detail="No speakable text provided.")

    voice = _pick_voice(clean_text, req.language)
    try:
        communicate = edge_tts.Communicate(clean_text, voice)
        audio_chunks = []
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_chunks.append(chunk["data"])
        if not audio_chunks:
            raise RuntimeError("Empty audio stream from TTS engine.")
        audio_bytes = b"".join(audio_chunks)
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        print(f"[TTS] Neural TTS failed ({voice}): {e}")
        raise HTTPException(status_code=503, detail=f"Neural TTS unavailable: {e}")
