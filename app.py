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

# Optional audio settings (useful for speech-to-text / AI processing)
mono_16k = st.checkbox("16kHz Mono WAV အဖြစ် ပြောင်းမည် (Speech / AI အတွက် သင့်တော်)", value=False)

if uploaded_file is not None:
    st.audio(uploaded_file)

    if st.button("WAV သို့ ပြောင်းမည်"):
        suffix = os.path.splitext(uploaded_file.name)[1].lower()
        base_name = os.path.splitext(uploaded_file.name)[0]

        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, f"input{suffix}")
            output_path = os.path.join(tmpdir, f"{base_name}.wav")

            with open(input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            cmd = ["ffmpeg", "-y", "-i", input_path, "-vn", "-acodec", "pcm_s16le"]
            if mono_16k:
                cmd.extend(["-ar", "16000", "-ac", "1"])
            cmd.append(output_path)

            with st.spinner("ပြောင်းလဲနေပါသည်..."):
                result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0 or not os.path.exists(output_path):
                st.error("ပြောင်းလဲရာတွင် error တက်သွားပါသည်။")
                st.code(result.stderr)
            else:
                with open(output_path, "rb") as wav_file:
                    wav_bytes = wav_file.read()

                st.success("ပြောင်းလဲပြီးပါပြီ။")
                st.audio(wav_bytes, format="audio/wav")
                st.download_button(
                    label="WAV ဖိုင် Download ဆွဲရန်",
                    data=wav_bytes,
                    file_name=f"{base_name}.wav",
                    mime="audio/wav",
                )
