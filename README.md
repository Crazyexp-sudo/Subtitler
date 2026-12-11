# 🎵 Subtitler

An AI-powered Python CLI and Streamlit web application that generates video subtitles (`.srt`), synced song lyrics (`.lrc`), and plain-text transcripts (`.txt`) from audio and video files—featuring vocal isolation via **Demucs** and two-stage **Japanese → English** lyric translation.

## ✨ Features

- **Web UI & CLI:** Run via an interactive browser interface (`Streamlit`) or directly from the terminal with live `Rich` progress bars.
- **Vocal Isolation (`--music`):** Uses **Demucs** (`htdemucs`) to strip background instruments before transcribing songs.
- **Two-Stage Japanese → English Translation:** Transcribes accurate Japanese lyrics using **faster-whisper** (`large-v3` with Voice Activity Detection) and translates them line-by-line into English, generating both English-only and **Bilingual (JP + EN)** synced lyrics.
- **Multiple Export Formats:** Download or save outputs as `.srt` (video subtitles), `.lrc` (time-synced karaoke lyrics), and `.txt` (plain text).
- **NVIDIA GPU Acceleration:** Runs `float16` inference on CUDA 12 GPUs (tested on RTX 3050 6GB) with automatic CPU fallback.

---

## 🛠️ Prerequisites

1. **Python 3.10+**
2. **FFmpeg:** Required for decoding `.mp3`, `.mp4`, `.m4a`, and `.mkv` files.
   - Windows: `winget install Gyan.FFmpeg`
   - Linux (Ubuntu/Debian): `sudo apt install ffmpeg`
   - macOS: `brew install ffmpeg`

---

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Crazyexp-sudo/Subtitler.git
   cd Subtitler
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### ⚡ Optional: NVIDIA GPU (CUDA 12) Setup on Windows
To run Whisper on an NVIDIA GPU (`--device cuda`):
```powershell
pip install --no-cache-dir nvidia-cublas-cu12 nvidia-cudnn-cu12
Copy-Item "venv\Lib\site-packages\nvidia\cublas\bin\*.dll" "venv\Lib\site-packages\ctranslate2\"
Copy-Item "venv\Lib\site-packages\nvidia\cudnn\bin\*.dll" "venv\Lib\site-packages\ctranslate2\"
```

---

## 💻 Usage

### 1. Web Interface (Streamlit)
Launch the browser UI to upload audio/video files, preview isolated lyrics, and download `.txt`, `.lrc`, `.srt`, or bilingual `.lrc` files:
```bash
streamlit run app.py
```

### 2. Command-Line Interface (CLI)
```bash
# Transcribe a spoken video or podcast into .srt and .txt
python -m subtitler.cli interview.mp4

# Isolate vocals from a song and generate synced .lrc lyrics on GPU
python -m subtitler.cli song.mp3 --music -f lrc txt -m large-v3 --device cuda

# Translate Japanese audio directly into English
python -m subtitler.cli japanese_clip.mp4 --translate -l ja -m small --device cuda
```

---

## 📂 Project Structure

```text
Subtitler/
├── subtitler/
│   ├── __init__.py
│   ├── cli.py            # Rich-powered command-line interface
│   ├── separator.py      # Demucs vocal isolation wrapper
│   ├── transcriber.py    # faster-whisper engine with VAD & progress tracking
│   ├── translator.py     # Two-stage Japanese → English lyric translator
│   └── exporters.py      # .srt, .lrc, and .txt formatters
├── tests/
│   └── test_exporters.py # Pytest unit tests for timestamp formatting
├── app.py                # Streamlit web UI
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 🧪 Running Tests

Run the unit test suite with `pytest`:
```bash
python -m pytest
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
