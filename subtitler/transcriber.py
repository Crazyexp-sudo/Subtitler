import os
import sys
from pathlib import Path

if sys.platform == "win32":
    nvidia_dir = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    for sub in ("cublas\\bin", "cudnn\\bin"):
        dll_path = nvidia_dir / sub
        if dll_path.exists():
            os.add_dll_directory(str(dll_path))

from faster_whisper import WhisperModel
from rich.console import Console
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeRemainingColumn,
)

console = Console()


def transcribe_audio(
    audio_path: Path,
    model_size: str = "base",
    device: str = "cpu",
    task: str = "transcribe",
    language: str | None = None,
) -> list[dict]:
    """Transcribes or translates audio into timestamped text segments."""
    compute_type = "float16" if device == "cuda" else "int8"

    with console.status(
        f"[bold cyan]Loading Whisper '{model_size}' model on {device}...",
        spinner="dots",
    ):
        model = WhisperModel(model_size, device=device, compute_type=compute_type)

    segments_generator, info = model.transcribe(
        str(audio_path),
        beam_size=5,
        task=task,
        language=language,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
        condition_on_previous_text=False,
        initial_prompt="日本語の歌詞です。" if language == "ja" else None,
    )

    total_duration = round(info.duration, 2)

    console.print(
        f"[bold green]✔[/bold green] Language: "
        f"[bold]{info.language}[/bold] ({info.language_probability:.0%}) "
        f"| Mode: [bold]{task}[/bold] | Duration: [bold]{total_duration}s[/bold]\n"
    )

    results = []
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(bar_width=35),
        TaskProgressColumn(),
        TimeRemainingColumn(),
        console=console,
    ) as progress:
        bar_task = progress.add_task(f"{task.capitalize()}ing...", total=total_duration)

        for seg in segments_generator:
            progress.console.print(
                f"[dim][{seg.start:06.2f}s -> {seg.end:06.2f}s][/dim] {seg.text.strip()}"
            )
            results.append(
                {"start": seg.start, "end": seg.end, "text": seg.text}
            )
            progress.update(bar_task, completed=min(seg.end, total_duration))

        progress.update(bar_task, completed=total_duration)

    return results
