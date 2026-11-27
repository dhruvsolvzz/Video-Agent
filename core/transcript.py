import os

import requests
from dotenv import load_dotenv

load_dotenv()

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_API_URL = "https://api.sarvam.ai/speech-to-text"
SARVAM_MODEL = os.getenv("SARVAM_MODEL", "saaras:v4")
SARVAM_LANGUAGE_CODE = os.getenv("SARVAM_LANGUAGE_CODE", "hi-IN")

_model = None


def load_model():
    global _model
    if _model is None:
        import whisper

        print(f"Loading Whisper model: {WHISPER_MODEL}...")
        _model = whisper.load_model(WHISPER_MODEL)
    return _model


def _transcribe_with_sarvam(audio_file: str, translate: bool = False) -> str:
    if not SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is required to transcribe Hindi audio")

    with open(audio_file, "rb") as audio:
        response = requests.post(
            SARVAM_API_URL,
            headers={"api-subscription-key": SARVAM_API_KEY},
            files={"file": (os.path.basename(audio_file), audio)},
            data={
                "model": SARVAM_MODEL,
                "mode": "translate" if translate else "transcribe",
                "language_code": SARVAM_LANGUAGE_CODE,
            },
            timeout=60,
        )
    response.raise_for_status()
    result = response.json()
    text = result.get("transcript")
    if not isinstance(text, str):
        raise ValueError("Sarvam response did not contain a transcript string")
    return text


def transcribe_chunk(audio_file: str, translate: bool = False) -> str:
    """
    Use Sarvam for Hindi audio and Whisper to produce English for other languages.
    """
    model = load_model()
    result = model.transcribe(audio_file, task="translate")
    language = result.get("language")
    if not isinstance(language, str):
        raise ValueError("Whisper did not identify the audio language")

    if language.lower() == "hi":
        return _transcribe_with_sarvam(audio_file, translate)
    text = result.get("text")
    if not isinstance(text, str):
        raise TypeError("Whisper returned a non-string transcription")
    return text


def transcribe_all(chunks: list[str], translate: bool = False) -> str:
    """
    Transcribe all chunks of audio and return the combined text.
    """
    combined_text = ""
    for chunk in chunks:
        text = transcribe_chunk(chunk, translate)
        combined_text += text + " "
    return combined_text.strip()
