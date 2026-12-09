from pathlib import Path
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
    audio_path: Path, model_size: str = "base", device: str = "cpu"
) -> list[dict]:
    """Transcribes audio into timestamped segments with a live Rich progress bar."""
    compute_type = "float16" if device == "cuda" else "int8"

    with console.status(
        f"[bold cyan]Loading Whisper '{model_size}' model on {device}...",
        spinner="dots",
    ):
        model = WhisperModel(model_size, device=device, compute_type=compute_type)

    segments_generator, info = model.transcribe(str(audio_path), beam_size=5)
    total_duration = round(info.duration, 2)

    console.print(
        f"[bold green]✔[/bold green] Detected language: "
        f"[bold]{info.language}[/bold] ({info.language_probability:.0%}) "
        f"| Duration: [bold]{total_duration}s[/bold]\n"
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
        task = progress.add_task("Transcribing...", total=total_duration)

        for seg in segments_generator:
            # Print each lyric/subtitle line cleanly above the progress bar
            progress.console.print(
                f"[dim][{seg.start:06.2f}s -> {seg.end:06.2f}s][/dim] {seg.text.strip()}"
            )
            results.append(
                {"start": seg.start, "end": seg.end, "text": seg.text}
            )
            # Advance bar to the current timestamp
            progress.update(task, completed=min(seg.end, total_duration))

        # Ensure the bar hits 100% at the end even if trailing silence was skipped
        progress.update(task, completed=total_duration)

    return results
