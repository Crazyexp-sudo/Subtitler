# Subtitler

An offline Python CLI tool that generates subtitles (`.srt`) and synced song lyrics (`.lrc`, `.txt`) from audio and video files using **faster-whisper** and **Demucs**.

## Features
- Transcribes speech and songs completely offline
- Optional vocal isolation (`--music`) to strip background instruments before transcribing
- Exports to `.srt` (video subtitles), `.lrc` (synced lyrics), and `.txt` (plain text)

## Installation
1. Install [FFmpeg](https://ffmpeg.org) on your system.
2. Clone the repository and install dependencies:
   ```bash
   git clone https://github.com
   cd subtitler
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Usage
```bash
# Generate subtitles for a video or podcast
python -m subtitler.cli video.mp4

# Generate synced lyrics for a song
python -m subtitler.cli song.mp3 --music -f lrc txt -m small
```
