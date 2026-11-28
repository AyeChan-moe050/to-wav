import os
import subprocess
import tempfile
import streamlit as st

st.set_page_config(page_title="Media to WAV Converter", page_icon="🎵")
st.title("MP4 / MP3 / M4A to WAV Converter")
st.write("`.mp4`, `.mp3`, `.m4a` ဖိုင်များကို `.wav` ဖိုင်အဖြစ် ပြောင်းလဲပြီး download ဆွဲနိုင်ပါသည်။")

uploaded_file = st.file_uploader(
    "ဖိုင်ရွေးချယ်ပါ (.mp4, .mp3, .m4a)",
    type=["mp4", "mp3", "m4a"],
)

size_mode = st.radio(
    "WAV Quality / Size ရွေးချယ်ပါ",
    [
        "MB အနည်းဆုံး (8kHz Mono, 8-bit - Size အသေးဆုံး / စကားပြော အကြမ်း)",
        "Speech / AI သင့်တော် (16kHz Mono, 16-bit - Size သင့်တင့် / ကြည်လင်)",
        "မူလ Quality နီးပါး (Stereo, 16-bit - Size ပိုကြီး)",
    ],
)

if uploaded_file is not None:
    orig_mb = uploaded_file.size / (1024 * 1024)
    st.caption(f"မူလ ဖိုင်ဆိုဒ်: {orig_mb:.2f} MB")
    st.audio(uploaded_file)

    if st.button("WAV သို့ ပြောင်းမည်"):
        suffix = os.path.splitext(uploaded_file.name)[1].lower()
        base_name = os.path.splitext(uploaded_file.name)[0]

        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, f"input{suffix}")
            output_path = os.path.join(tmpdir, f"{base_name}.wav")

            with open(input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            if size_mode.startswith("MB အနည်းဆုံး"):
                # Smallest WAV size: 8000 Hz, 1 channel (mono), 8-bit unsigned PCM
                cmd = [
                    "ffmpeg", "-y", "-i", input_path,
                    "-vn", "-acodec", "pcm_u8", "-ar", "8000", "-ac", "1",
                    output_path,
                ]
            elif size_mode.startswith("Speech / AI"):
                cmd = [
                    "ffmpeg", "-y", "-i", input_path,
                    "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
                    output_path,
                ]
            else:
                cmd = [
                    "ffmpeg", "-y", "-i", input_path,
                    "-vn", "-acodec", "pcm_s16le",
                    output_path,
                ]

            with st.spinner("ပြောင်းလဲနေပါသည်..."):
                result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0 or not os.path.exists(output_path):
                st.error("ပြောင်းလဲရာတွင် error တက်သွားပါသည်။")
                st.code(result.stderr)
            else:
                with open(output_path, "rb") as wav_file:
                    wav_bytes = wav_file.read()

                wav_mb = len(wav_bytes) / (1024 * 1024)
                st.success(f"ပြောင်းလဲပြီးပါပြီ။ ထွက်လာသော WAV ဆိုဒ်: {wav_mb:.2f} MB")
                st.audio(wav_bytes, format="audio/wav")
                st.download_button(
                    label=f"WAV Download ({wav_mb:.2f} MB)",
                    data=wav_bytes,
                    file_name=f"{base_name}.wav",
                    mime="audio/wav",
                )
