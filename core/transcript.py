import whisper
import os 

WHISPER_MODEL = os.getenv('WHISPER_MODEL' , "small")  # You can change this to "small", "medium", or "large" based on your needs

_model = None

def load_model():
    global _model
    if _model is None:
        print(f"Loading Whisper model: {WHISPER_MODEL}...")
        _model = whisper.load_model(WHISPER_MODEL)
    return _model

def transcribe_chunk(audio_file: str  , translate :bool = False) -> str:
    """
    Transcribe audio using OpenAI's Whisper model.
    """
    model = load_model()
    result = model.transcribe(
        audio_file,
        task="translate" if translate else "transcribe",
    )
    text = result["text"]
    if not isinstance(text, str):
        raise TypeError("Whisper returned a non-string transcription")
    return text

def transcribe_all(chunks: list[str] , translate :bool = False) -> str:
    """
    Transcribe all chunks of audio and return the combined text.
    """
    combined_text = ""
    for chunk in chunks:
        text = transcribe_chunk(chunk, translate)
        combined_text += text + " "
    return combined_text.strip()
