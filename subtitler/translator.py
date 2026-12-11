from deep_translator import GoogleTranslator

def translate_segments(
    segments: list[dict], source: str = "ja", target: str = "en"
) -> list[dict]:
    """Translates transcribed segments into English while keeping original text."""
    translator = GoogleTranslator(source=source, target=target)
    translated = []

    for seg in segments:
        original = seg["text"].strip()
        if not original:
            continue
        english = translator.translate(original)
        translated.append(
            {
                "start": seg["start"],
                "end": seg["end"],
                "original": original,
                "text": english,
            }
        )
    return translated
