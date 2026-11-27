import os
import requests
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()

# Keep uploads below Sarvam's synchronous endpoint duration limit.
SARVAM_PIECE_SECONDS = 25
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
SARVAM_STT_TRANSLATE_URL = "https://api.sarvam.ai/speech-to-text-translate"
SARVAM_MODEL = os.getenv("SARVAM_STT_MODEL", "saaras:v2.5")

_model = None


def load_model():
    global _model  
    if _model is None:
        import whisper

        print(f"Loading Whisper model: {WHISPER_MODEL} ...")
        _model = whisper.load_model(WHISPER_MODEL)
        print("Whisper model loaded.")
    return _model


def _send_to_sarvam(piece_path: str) -> str:
    """Send one ≤30s WAV file to Sarvam and return the English transcript."""
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is required to transcribe Hindi audio")

    with open(piece_path, "rb") as f:
        files = {"file": (os.path.basename(piece_path), f, "audio/wav")}
        data = {"model": SARVAM_MODEL, "with_diarization": "false"}
        response = requests.post(
            SARVAM_STT_TRANSLATE_URL,
            headers={"api-subscription-key": api_key},
            files=files,
            data=data,
            timeout=120,
        )

    response.raise_for_status()
    result = response.json()
    transcript = result.get("transcript") if isinstance(result, dict) else None
    if not isinstance(transcript, str):
        raise ValueError("Sarvam response did not contain a transcript string")
    return transcript


def transcribe_chunk_sarvam(chunk_path: str) -> str:
    """
    Split long chunks into short requests and join Sarvam's English transcripts.
    """
    audio = AudioSegment.from_wav(chunk_path)
    piece_ms = SARVAM_PIECE_SECONDS * 1000
    transcripts = []
    total_pieces = (len(audio) + piece_ms - 1) // piece_ms

    for i, start in enumerate(range(0, len(audio), piece_ms)):
        piece = audio[start: start + piece_ms]
        piece_path = f"{chunk_path}_sv_{i}.wav"
        piece.export(piece_path, format="wav")
        try:
            print(f"  → Sarvam piece {i + 1}/{total_pieces} ...")
            transcripts.append(_send_to_sarvam(piece_path))
        finally:
            if os.path.exists(piece_path):
                os.remove(piece_path)

    return " ".join(transcripts).strip()


def transcribe_chunk(chunk_path: str) -> str:
    """Use Sarvam for Hindi; translate all other languages to English with Whisper."""
    result = load_model().transcribe(chunk_path, task="translate")
    language = result.get("language")
    if not isinstance(language, str):
        raise ValueError("Whisper did not identify the audio language")

    if language.lower() == "hi":
        return transcribe_chunk_sarvam(chunk_path)
    transcript = result.get("text")
    if not isinstance(transcript, str):
        raise TypeError("Whisper returned a non-string transcription")
    return transcript


def transcribe_all(chunks: list[str]) -> str:
    transcripts = []
    for i, chunk in enumerate(chunks):
        print(f"Transcribing chunk {i + 1}/{len(chunks)}...")
        transcripts.append(transcribe_chunk(chunk))
    print("Transcription complete.")
    return " ".join(transcripts).strip()