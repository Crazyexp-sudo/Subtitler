from pathlib import Path
from faster_whisper import WhisperModel


def transcribe_audio(
    audio_path: Path, model_size: str = "base", device: str = "cpu"
) -> list[dict]:
    """Transcribes audio into a list of timestamped text segments."""
    print(f"Loading Whisper '{model_size}' model on {device}...")
    compute_type = "float16" if device == "cuda" else "int8"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)

    segments_generator, info = model.transcribe(str(audio_path), beam_size=5)
    print(
        f"Detected language: {info.language}"
        f" ({info.language_probability:.0%})"
    )

    results = []
    for seg in segments_generator:
        print(f"[{seg.start:.2f}s -> {seg.end:.2f}s] {seg.text.strip()}")
        results.append({"start": seg.start, "end": seg.end, "text": seg.text})
    return results
