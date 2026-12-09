import argparse
from pathlib import Path
from subtitler.exporters import save_outputs
from subtitler.separator import isolate_vocals
from subtitler.transcriber import transcribe_audio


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

    args = parser.parse_args()
    input_path = Path(args.input)

    if not input_path.exists():
        print(f"Error: File '{input_path}' not found.")
        return

    target_audio = input_path
    if args.music:
        target_audio = isolate_vocals(str(input_path))

    segments = transcribe_audio(
        target_audio, model_size=args.model, device=args.device
    )
    output_base = input_path.with_suffix("")
    save_outputs(segments, output_base, args.formats)
    print(f"Done! Generated: {', '.join(args.formats)}")


if __name__ == "__main__":
    main()
