from utils.audio_processor import (
    chunk_audio,
    convert_audio_to_wav,
    download_youtube_audio,
    process_input,
)


def convert_to_wav(input_path: str) -> str:
    return convert_audio_to_wav(input_path, input_path)

