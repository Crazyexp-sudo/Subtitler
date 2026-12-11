import tempfile
from pathlib import Path
import streamlit as st
from subtitler.exporters import format_lrc_time, format_srt_time
from subtitler.separator import isolate_vocals
from subtitler.transcriber import transcribe_audio
from subtitler.translator import translate_segments

st.set_page_config(page_title="Subtitler AI", page_icon="🎵", layout="centered")
st.title("🎵 Subtitler — Lyrics & Subtitle Generator")
st.caption("High-accuracy transcription & Japanese → English lyric translation")

with st.sidebar:
    st.header("Settings")
    mode = st.radio(
        "Mode",
        [
            "Transcribe (Original Language)",
            "Translate to English (Two-Stage Japanese → English)",
        ],
    )
    source_lang = st.selectbox(
        "Source Language",
        options=["Auto-detect", "Japanese (ja)", "English (en)"],
        index=1 if "Translate" in mode else 0,
    )
    model_size = st.selectbox(
        "Whisper Model Size",
        options=["tiny", "base", "small", "medium", "large-v3"],
        index=4,  # Defaults to 'large-v3' for best Japanese lyric accuracy on RTX 3050
        help="'large-v3' fits in 6 GB VRAM and gives the cleanest Japanese lyrics.",
    )
    device = st.selectbox("Device", options=["cuda", "cpu"], index=0)
    is_music = st.checkbox(
        "Isolate vocals first (Demucs)",
        value=True,
        help="Strips background instruments before transcribing.",
    )

uploaded_file = st.file_uploader(
    "Upload an audio or video file",
    type=["mp3", "wav", "m4a", "flac", "mp4", "mkv"],
)

if uploaded_file is not None:
    st.audio(uploaded_file)

    if st.button("Generate Subtitles / Lyrics", type="primary"):
        lang_code = None
        if "Japanese" in source_lang:
            lang_code = "ja"
        elif "English" in source_lang:
            lang_code = "en"

        is_translate = "Translate" in mode

        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = Path(tmp_dir) / uploaded_file.name
            input_path.write_bytes(uploaded_file.getbuffer())

            target_audio = input_path
            if is_music:
                with st.spinner("Step 1/3: Separating vocals with Demucs..."):
                    target_audio = isolate_vocals(
                        str(input_path), output_dir=f"{tmp_dir}/stems"
                    )

            with st.spinner(f"Step 2/3: Transcribing audio with Whisper ({model_size})..."):
                segments = transcribe_audio(
                    target_audio,
                    model_size=model_size,
                    device=device,
                    task="transcribe",
                    language=lang_code,
                )

            if is_music and target_audio.exists() and target_audio != input_path:
                target_audio.unlink(missing_ok=True)

        if is_translate:
            with st.spinner("Step 3/3: Translating Japanese lyrics into English..."):
                segments = translate_segments(
                    segments, source=lang_code or "ja", target="en"
                )

        # Build standard English / transcribed outputs
        txt_output = "\n".join(seg["text"].strip() for seg in segments)
        lrc_output = "\n".join(
            f"{format_lrc_time(seg['start'])} {seg['text'].strip()}"
            for seg in segments
        )
        srt_blocks = [
            f"{idx}\n{format_srt_time(seg['start'])} --> {format_srt_time(seg['end'])}\n{seg['text'].strip()}\n"
            for idx, seg in enumerate(segments, start=1)
        ]
        srt_output = "\n".join(srt_blocks)

        st.success("Done!")

        if is_translate:
            bilingual_lrc = "\n".join(
                f"{format_lrc_time(seg['start'])} {seg['original']}  |  {seg['text'].strip()}"
                for seg in segments
            )
            tab_bi, tab_txt, tab_lrc, tab_srt = st.tabs(
                [
                    "Bilingual (JP + EN)",
                    "English Lyrics (.txt)",
                    "Synced Lyrics (.lrc)",
                    "Subtitles (.srt)",
                ]
            )
            with tab_bi:
                st.text_area("Bilingual Synced Lyrics", bilingual_lrc, height=280)
                st.download_button(
                    "Download Bilingual .lrc",
                    bilingual_lrc,
                    file_name=f"{input_path.stem}_bilingual.lrc",
                )
        else:
            tab_txt, tab_lrc, tab_srt = st.tabs(
                ["Plain Lyrics (.txt)", "Synced Lyrics (.lrc)", "Subtitles (.srt)"]
            )

        with tab_txt:
            st.text_area("Lyrics", txt_output, height=250)
            st.download_button(
                "Download .txt", txt_output, file_name=f"{input_path.stem}.txt"
            )

        with tab_lrc:
            st.text_area("Synced LRC", lrc_output, height=250)
            st.download_button(
                "Download .lrc", lrc_output, file_name=f"{input_path.stem}.lrc"
            )

        with tab_srt:
            st.text_area("SRT Subtitles", srt_output, height=250)
            st.download_button(
                "Download .srt", srt_output, file_name=f"{input_path.stem}.srt"
            )
