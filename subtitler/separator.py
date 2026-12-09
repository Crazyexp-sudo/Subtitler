import shutil
import subprocess
from pathlib import Path
from rich.console import Console

console = Console()


def isolate_vocals(audio_path: str, output_dir: str = "temp_stems") -> Path:
    """Separates vocals from background instruments using Demucs."""
    with console.status(
        "[bold magenta]Isolating vocals with Demucs (this may take a minute)...",
        spinner="dots",
    ):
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
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    console.print("[bold green]✔[/bold green] Vocal isolation complete!\n")

    song_name = Path(audio_path).stem
    vocals_path = Path(output_dir) / "htdemucs" / song_name / "vocals.wav"

    clean_vocals = Path(f"{song_name}_vocals.wav")
    shutil.copy(vocals_path, clean_vocals)
    shutil.rmtree(output_dir, ignore_errors=True)
    return clean_vocals
