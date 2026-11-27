# Video Agent

Video Agent turns audio from a YouTube video or a local audio file into an
English meeting-style transcript, summary, action items, decisions, and open
questions. It also builds a local vector index so you can ask questions about
the transcript in an interactive command-line chat.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Setup](#setup)
- [Run](#run)
- [Project structure](#project-structure)
- [Generated data and privacy](#generated-data-and-privacy)
- [Current limitations](#current-limitations)
- [Troubleshooting](#troubleshooting)

## Features

- Accepts a YouTube URL or a local audio file.
- Converts local audio to mono, 16 kHz WAV and splits it into 10-minute
  chunks for transcription.
- Uses local Whisper transcription and translation for most languages.
- Uses the Sarvam speech-to-text-translate API for Hindi audio detected by
  Whisper.
- Uses Mistral to generate a title, a concise summary, action items, key
  decisions, and open questions.
- Uses Hugging Face sentence-transformer embeddings and ChromaDB to retrieve
  relevant transcript passages for question answering.
- Keeps the question-and-answer interaction available in the terminal after
  the analysis completes.

## How it works

1. The input is downloaded (for YouTube) or converted (for a local file).
2. Audio is split into chunks and transcribed. Whisper runs locally; when it
   identifies Hindi, the audio is sent to Sarvam for English transcription and
   translation.
3. The transcript is sent to Mistral to create the title, summary, and meeting
   notes.
4. The transcript is split, embedded, and saved in a local ChromaDB collection.
   The command-line chat retrieves relevant passages and asks Mistral to answer
   based only on that context.

## Requirements

- Python with versions supported by PyTorch and `openai-whisper`.
- FFmpeg installed and available on `PATH`. `pydub` uses FFmpeg to read,
  convert, and export audio.
- A Mistral API key for title generation, summaries, meeting-note extraction,
  and transcript chat.
- A Sarvam API key if the input is Hindi. Other audio uses local Whisper
  transcription and translation.
- An internet connection for YouTube downloads, API calls, and initial model
  downloads.

Dependencies are listed in [`Requirements.txt`](Requirements.txt). The
requirements also include Streamlit, but this repository currently provides a
terminal interface rather than a Streamlit app.

## Setup

Create and activate a virtual environment from the project directory.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r Requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r Requirements.txt
```

Install FFmpeg using your operating system's package manager or the official
FFmpeg distribution, then confirm the `ffmpeg` executable is available on
`PATH`.

Create a local environment file from the example:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Set the keys and, if desired, model names in `.env`:

```dotenv
MISTRAL_API_KEY=your_mistral_api_key
SARVAM_API_KEY=your_sarvam_api_key
SARVAM_STT_MODEL=saaras:v2.5
WHISPER_MODEL=small
```

`MISTRAL_API_KEY` is needed for the LLM-powered analysis and chat.
`SARVAM_API_KEY` is only needed when the audio is identified as Hindi.
`WHISPER_MODEL` defaults to `small`; Whisper downloads the selected model the
first time it is loaded.

## Run

Start the interactive CLI:

```bash
python main.py
```

When prompted, enter a YouTube URL or a path to a local audio file. After
processing, the program prints the generated title, summary, action items,
decisions, and open questions, then starts a transcript Q&A session. Enter
`exit`, `quit`, or `q` to leave the chat.

Local paths are resolved relative to the current working directory unless an
absolute path is provided.

## Project structure

```text
.
├── app.py                  # Audio helper functions
├── main.py                 # CLI pipeline and interactive transcript chat
├── Requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── core/
│   ├── extractor.py        # Action items, decisions, and open questions
│   ├── rag_engine.py       # Retrieval-augmented transcript Q&A
│   ├── summarise.py        # Transcript summary and title generation
│   ├── transcript.py       # Whisper and Sarvam transcription
│   ├── translate.py        # Reserved for translation functionality
│   └── vector_store.py     # ChromaDB and embedding setup
└── utils/
    └── audio_processor.py  # Downloading, conversion, and audio chunking
```

## Generated data and privacy

- YouTube audio and processed audio chunks are written under `downloads/` or
  alongside the input audio.
- ChromaDB data is stored in `vector_db/`.
- The vector store uses a single `meeting_transcript` collection. Building a
  new RAG chain clears that collection before indexing the new transcript, so
  it is not a multi-meeting archive.
- Whisper transcription runs locally. For Hindi audio, short audio segments
  are sent to Sarvam. The transcript is sent to Mistral for analysis and
  question answering.
- Keep API keys in `.env`; do not commit that file. `.env` is ignored by Git.

## Current limitations

- Processing is sequential and can take time: audio conversion, model loading,
  transcription, LLM requests, and embedding all happen in the run.
- The project currently has no implemented Streamlit interface, export
  workflow, or automated test suite.
- `app.py` exposes audio helper functions; it is not an application launcher.
- The persistent ChromaDB collection is replaced on each pipeline run.

## Troubleshooting

**FFmpeg not found**  
Install FFmpeg and add its executable directory to `PATH`. Restart the
terminal after changing `PATH`.

**Missing or invalid Mistral credentials**  
Set `MISTRAL_API_KEY` in `.env`. Mistral is used for the title, summary,
extraction, and chat.

**Hindi transcription fails**  
Check that `SARVAM_API_KEY` is set and that the configured Sarvam model is
available to your account.

**YouTube download fails**  
Check the URL and your network connection. YouTube availability and download
behavior can change over time; `yt-dlp` is used for downloading.

**First run is slow**  
Whisper and the sentence-transformer embedding model may need to download
before they can be used.
