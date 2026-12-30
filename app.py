
import re
import streamlit as st
from google import genai
from google.genai import types
from youtube_transcript_api import YouTubeTranscriptApi

# Page setup
st.set_page_config(
    page_title="YouTube AI Summarizer",
    page_icon="🎬",
    layout="centered"
)

st.title("🎬 YouTube AI Video Summarizer")
st.write("Summarize YouTube videos in different languages using AI.")

# API key
api_key = st.text_input(
    "Enter your Gemini API Key",
    type="password",
    help="Your API key stays in this app session. Never share it publicly."
)

# Video URL
video_url = st.text_input(
    "Paste YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

# Summary language
language = st.selectbox(
    "Choose Summary Language",
    [
        "English",
        "Kannada",
        "Hindi",
        "Tamil",
        "Telugu",
        "Malayalam",
        "Marathi",
        "Bengali",
        "Urdu",
        "Spanish",
        "French",
        "German",
        "Japanese",
        "Chinese",
        "Other"
    ]
)

if language == "Other":
    language = st.text_input("Enter your preferred language")

summary_type = st.selectbox(
    "Summary Type",
    ["Detailed Summary", "Short Summary", "Bullet Points", "Study Notes"]
)


def get_video_id(url):
    patterns = [
        r"(?:youtube\.com/watch\?v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})"
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def create_prompt(language, summary_type):
    return f"""
    Analyze the actual content of this YouTube video.

    Create a {summary_type.lower()} in {language}.

    Requirements:
    1. Identify the main topic.
    2. Explain the important points clearly.
    3. Include important examples and explanations.
    4. Include key takeaways.
    5. Do not invent information that is not in the video.
    6. If the video contains multiple topics, cover all major topics.
    7. Use clear and easy-to-understand language.
    8. Translate the explanation into {language}.

    Make the summary useful for students.
    """


if st.button("✨ Generate Summary", type="primary"):

    if not api_key:
        st.error("Please enter your Gemini API key.")

    elif not video_url:
        st.error("Please paste a YouTube video URL.")

    elif not get_video_id(video_url):
        st.error("Please enter a valid YouTube video URL.")

    elif not language:
        st.error("Please enter a summary language.")

    else:
        try:
            client = genai.Client(api_key=api_key)
            video_id = get_video_id(video_url)
            prompt = create_prompt(language, summary_type)

            st.info("AI is analyzing your video. Please wait...")

            # Method 1: Analyze the actual YouTube video.
            try:
                video_part = types.Part(
                    file_data=types.FileData(
                        file_uri=video_url
                    )
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[video_part, prompt]
                )

                if response.text:
                    st.success("Video analyzed successfully!")
                    st.subheader("📝 Your Video Summary")
                    st.markdown(response.text)
                    st.caption("Source: Direct AI video analysis")
                else:
                    raise ValueError("Gemini returned an empty response.")

            except Exception as video_error:

                # Method 2: Try available YouTube captions.
                st.warning(
                    "Direct video analysis was unsuccessful. "
                    "Trying available captions..."
                )

                try:
                    transcript = YouTubeTranscriptApi().fetch(video_id)

                    transcript_text = "\n".join(
                        snippet.text for snippet in transcript
                    )

                    if not transcript_text.strip():
                        raise ValueError("No transcript text was found.")

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[
                            prompt,
                            "Summarize this video transcript:\n"
                            + transcript_text
                        ]
                    )

                    if response.text:
                        st.success("Summary generated using captions!")
                        st.subheader("📝 Your Video Summary")
                        st.markdown(response.text)
                        st.caption("Source: YouTube captions")
                    else:
                        st.error("Gemini returned an empty summary.")

                except Exception as transcript_error:
                    st.error(
                        "Unable to summarize this video using either method."
                    )
                    st.write("Possible reasons:")
                    st.write("- The video is private or restricted.")
                    st.write("- The video cannot be accessed by Gemini.")
                    st.write("- Captions are unavailable.")
                    st.write("- The API model or service is temporarily unavailable.")

                    with st.expander("Technical error details"):
                        st.write("Video analysis error:", str(video_error))
                        st.write("Caption error:", str(transcript_error))

        except Exception as error:
            st.error("Something went wrong.")
            st.code(str(error))

st.divider()
st.caption("Powered by Python, Streamlit and Google Gemini AI")
