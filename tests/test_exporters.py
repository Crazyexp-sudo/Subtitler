from pathlib import Path
from subtitler.exporters import format_lrc_time, format_srt_time, save_outputs


def test_format_srt_time():
    assert format_srt_time(0) == "00:00:00,000"
    assert format_srt_time(65.5) == "00:01:05,500"
    assert format_srt_time(3661.25) == "01:01:01,250"


def test_format_lrc_time():
    assert format_lrc_time(0) == "[00:00.00]"
    assert format_lrc_time(125.4) == "[02:05.40]"


def test_save_outputs(tmp_path: Path):
    segments = [{"start": 1.0, "end": 3.5, "text": " Hello world "}]
    base = tmp_path / "sample"

    save_outputs(segments, base, ["txt", "lrc", "srt"])

    assert (tmp_path / "sample.txt").read_text(
        encoding="utf-8"
    ) == "Hello world"
    assert (tmp_path / "sample.lrc").read_text(
        encoding="utf-8"
    ) == "[00:01.00] Hello world"
    assert "00:00:01,000 --> 00:00:03,500\nHello world" in (
        tmp_path / "sample.srt"
    ).read_text(encoding="utf-8")
