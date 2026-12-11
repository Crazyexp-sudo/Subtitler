import argparse
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from subtitler.exporters import save_outputs
from subtitler.separator import isolate_vocals
from subtitler.transcriber import transcribe_audio

console = Console()


def main():
    parser = argparse.ArgumentParser(
        prog="subtitler",
        description=(
            "Generate subtitles (.srt) and lyrics (.lrc, .txt) from audio/video"
            " files."
        ),
    )
    parser.add_argument("input", help="Path to the audio or video file")
    parser.add_argument(
        "-f",
        "--formats",
        nargs="+",
        default=["srt", "txt"],
        choices=["srt", "lrc", "txt"],
        help="Output formats to generate (default: srt txt)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: base)",
    )
    parser.add_argument(
        "--music",
        action="store_true",
        help="Isolate vocals first using Demucs (best for songs)",
    )
    parser.add_argument(
        "--device",
        default="cpu",
        choices=["cpu", "cuda"],
        help="Compute device (default: cpu)",
    )
    parser.add_argument(
        "--translate",
        action="store_true",
        help="Translate spoken/sung audio directly into English",
    )
    parser.add_argument(
        "-l",
        "--language",
        default=None,
        help="Source language code (e.g., 'ja' for Japanese, 'en' for English)",
    )

    args = parser.parse_args()
    input_path = Path(args.input)

    if not input_path.exists():
        console.print(f"[bold red]Error:[/bold red] File '{input_path}' not found.")
        return

    console.print(
        Panel.fit(
            f"[bold cyan]Subtitler[/bold cyan] | Processing [bold]{input_path.name}[/bold]",
            border_style="cyan",
        )
    )

    target_audio = input_path
    if args.music:
        target_audio = isolate_vocals(str(input_path))

    task_mode = "translate" if args.translate else "transcribe"
    segments = transcribe_audio(
        target_audio,
        model_size=args.model,
        device=args.device,
        task=task_mode,
        language=args.language,
    )

    output_base = input_path.with_suffix("")
    save_outputs(segments, output_base, args.formats)

    saved_files = ", ".join(f"{output_base.name}.{ext}" for ext in args.formats)
    console.print(
        f"\n[bold green]✔ Done![/bold green] Saved: [bold]{saved_files}[/bold]"
    )


if __name__ == "__main__":
    main()
