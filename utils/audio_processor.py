import yt_dlp
import os
from typing import Any, TypedDict, cast
from pydub import AudioSegment

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


class _YtDlpOptions(TypedDict):
    format: str
    outtmpl: str
    postprocessors: list[dict[str, str]]


def download_youtube_audio(url: str) -> str:
    """
    Download audio from YouTube.
    """
    ydl_opts: _YtDlpOptions = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        
    }
    # yt-dlp's type declaration requires options that its runtime defaults.
    with yt_dlp.YoutubeDL(cast(Any, ydl_opts)) as ydl:
        info_dict = ydl.extract_info(url, download=True)
        prepared_file = ydl.prepare_filename(info_dict)
        audio_file = os.path.splitext(prepared_file)[0] + ".wav"
    return audio_file


def convert_audio_to_wav(input_file: str, output_file: str) -> str:
    """
    Convert audio to mono, 16 kHz WAV format.
    """
    output_file = os.path.splitext(output_file)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_file)
    audio = audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_file, format="wav")
    return output_file


def chunk_audio(audio_file: str, chunk_minutes: int = 10) -> list[str]:
    """
    Split a WAV file into chunks, save them beside the source, and return paths.
    """
    if chunk_minutes <= 0:
        raise ValueError("chunk_minutes must be greater than zero")

    audio = AudioSegment.from_wav(audio_file)
    chunk_size = chunk_minutes * 60 * 1000
    chunks = []
    chunk_path = f"{audio_file}_chunk"
    for i, start in enumerate(range(0, len(audio), chunk_size)):
        output_path = f"{chunk_path}_{i}.wav"
        audio[start:start + chunk_size].export(output_path, format="wav")
        chunks.append(output_path)
    return chunks


def process_input(source: str) -> list[str]:
    """
    Download or convert an input file, then return paths to its audio chunks.
    """
    if source.startswith(("http://", "https://")):
        audio_file = download_youtube_audio(source)
    else:
        if not os.path.isfile(source):
            raise FileNotFoundError(f"Audio input does not exist: {source}")
        audio_file = convert_audio_to_wav(source, source)

    print("Chunking audio...")
    chunks = chunk_audio(audio_file, 10)
    if not chunks:
        raise ValueError("Audio input contains no audio to transcribe")
    return chunks


def process_youtube_audio(url: str) -> list[str]:
    """Backward-compatible name for processing a URL or local audio file."""
    return process_input(url)