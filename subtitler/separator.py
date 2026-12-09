import shutil
import subprocess
from pathlib import Path


def isolate_vocals(audio_path: str, output_dir: str = "temp_stems") -> Path:
    """Separates vocals from background instruments using Demucs."""
    print("Isolating vocals (this may take a minute)...")
    subprocess.run(
        [
            "demucs",
            "--two-stems=vocals",
            "-n",
            "htdemucs",
            "-o",
            output_dir,
            audio_path,
        ],
        check=True,
    )
    song_name = Path(audio_path).stem
    vocals_path = Path(output_dir) / "htdemucs" / song_name / "vocals.wav"

    # Copy vocals out before cleaning temporary files
    clean_vocals = Path(f"{song_name}_vocals.wav")
    shutil.copy(vocals_path, clean_vocals)
    shutil.rmtree(output_dir, ignore_errors=True)
    return clean_vocals
