from pathlib import Path


def format_srt_time(seconds: float) -> str:
    """Converts seconds to SRT timestamp format: HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_lrc_time(seconds: float) -> str:
    """Converts seconds to LRC lyric timestamp format: [MM:SS.xx]"""
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"[{minutes:02d}:{secs:05.2f}]"


def save_outputs(segments: list, base_path: Path, formats: list[str]):
    """Exports transcribed segments into requested file formats."""
    if "txt" in formats:
        lines = [seg["text"].strip() for seg in segments]
        base_path.with_suffix(".txt").write_text(
            "\n".join(lines), encoding="utf-8"
        )

    if "lrc" in formats:
        lines = [
            f"{format_lrc_time(seg['start'])} {seg['text'].strip()}"
            for seg in segments
        ]
        base_path.with_suffix(".lrc").write_text(
            "\n".join(lines), encoding="utf-8"
        )

    if "srt" in formats:
        blocks = []
        for idx, seg in enumerate(segments, start=1):
            start = format_srt_time(seg["start"])
            end = format_srt_time(seg["end"])
            blocks.append(f"{idx}\n{start} --> {end}\n{seg['text'].strip()}\n")
        base_path.with_suffix(".srt").write_text(
            "\n".join(blocks), encoding="utf-8"
        )
