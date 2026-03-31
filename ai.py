import streamlit as st
from google import genai
from gtts import gTTS
from moviepy.editor import *
import requests
import os
import time

# 🔑 API KEYS
GEMINI_API_KEY = "AIzaSyCyoMPJqa3lJUzaNq1YhGoVOtfAX75pOHM"
PEXELS_API_KEY = "Af5WeaLeFmo7gSydOjaH2SdiuLbHBKSRxwzpoMAsPleEgebc7nJaJm0T"

client = genai.Client(api_key=GEMINI_API_KEY)

st.title("🎬 AI ki subani suno sagar se kahani")

# 🎥 Download videos
def download_videos(query):
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": 3}

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    if not os.path.exists("videos"):
        os.makedirs("videos")

    video_files = []

    try:
        for i, vid in enumerate(data.get("videos", [])):
            video_url = vid["video_files"][0]["link"]
            video_data = requests.get(video_url).content

            file_name = f"videos/video{i}.mp4"
            with open(file_name, "wb") as f:
                f.write(video_data)

            video_files.append(file_name)
    except:
        st.error("Video download error ❌")

    return video_files


# 🎯 UI
topic = st.text_input("Enter your topic:")

if st.button("Generate Reel"):
    if topic:
        try:
            # 🧠 Hindi Script
            response = client.models.generate_content(
                model="models/gemini-2.5-flash",
                contents=f"""
सिर्फ एक Instagram reel के लिए script लिखो।

Rules:
- केवल script लिखो (कोई title नहीं)
- आसान और बोलचाल की हिंदी
- छोटी-छोटी लाइनें
- भावनात्मक और relatable
- हर लाइन नई लाइन में हो

Topic: {topic}
"""
            )

            script = response.text

            # 🧹 Clean script
            lines = script.split("\n")
            clean_lines = []
            for line in lines:
                if len(line.strip()) > 0 and not any(word in line.lower() for word in ["title", "script", "here"]):
                    clean_lines.append(line.strip())

            final_script = "\n".join(clean_lines)

            st.subheader("📜 Script:")
            st.write(final_script)

            # 🎤 Hindi Voice
            tts = gTTS(final_script, lang='hi')
            tts.save("output.mp3")
            time.sleep(1)

            st.audio("output.mp3")

            # 🎧 Load audio
            audio = AudioFileClip("output.mp3")

            # 🎥 Download videos
            video_files = download_videos(topic)

            if len(video_files) == 0:
                st.error("No videos found ❌")
            else:
                clips = []
                total_duration = 0

                # 🎬 Create cinematic clips
                while total_duration < audio.duration:
                    for vid in video_files:
                        clip = VideoFileClip(vid)

                        if total_duration + clip.duration > audio.duration:
                            clip = clip.subclip(0, audio.duration - total_duration)

                        # 📱 vertical
                        clip = clip.resize((720, 1280))

                        # 🔍 zoom effect
                        clip = clip.fx(vfx.resize, lambda t: 1 + 0.03 * t)

                        # ✨ fade
                        clip = clip.fadein(1).fadeout(1)

                        clips.append(clip)
                        total_duration += clip.duration

                        if total_duration >= audio.duration:
                            break

                video = concatenate_videoclips(clips, method="compose")

                # 🎵 Background music (optional file)
                if os.path.exists("music.mp3"):
                    music = AudioFileClip("music.mp3").volumex(0.2)
                    final_audio = CompositeAudioClip([audio, music.set_duration(audio.duration)])
                    video = video.set_audio(final_audio)
                else:
                    video = video.set_audio(audio)

                # 💾 Save video
                video.write_videofile("output.mp4", fps=24)

                st.video("output.mp4")

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Enter topic first!")
