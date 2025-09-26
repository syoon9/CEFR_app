# app.py
import streamlit as st
import requests
import os

# The URL of your local server's analysis endpoint
# Define your API URLs for each analysis type

# Get the backend API URL from an environment variable.
# Use a default for local testing.

BACKEND_URL = "https://cganalyzer-back-end-617768269932.asia-northeast1.run.app"
API_URL_SENTENCE = f"{BACKEND_URL}/api/analyze_sentence"
API_URL_TEXT = f"{BACKEND_URL}/api/analyze_text"


def analyze_sentence(text):
    """Sends a single sentence to the local server for analysis."""
    try:
        response = requests.post(API_URL_SENTENCE, data={'message': text})
        if response.status_code == 200:
            return response.text
        else:
            st.error(f"Server error for sentence analysis: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error(f"Could not connect to the backend server at {API_URL_SENTENCE}. Please ensure the backend is deployed and the URL is correct.")
        return None

def analyze_text(text):
    """Sends a larger body of text to the local server for analysis."""
    try:
        response = requests.post(API_URL_TEXT, data={'message': text})
        if response.status_code == 200:
            return response.text
        else:
            st.error(f"Server error for text analysis: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error(f"Could not connect to the backend server at {API_URL_TEXT}. Please ensure the backend is deployed and the URL is correct.")
        return None


# --- Part 2: The Streamlit UI ---
st.set_page_config(page_title="CEFR-based Grammatical Level Analyzer", layout="wide")

st.title("CEFR-based Grammatical Level Analyzer")
st.markdown("The Google Cloud CEFR Grammar Analyzer is an application that analyzes English sentences and identifies the CEFR level of their grammatical items, using the [CEFR-J Grammar Profile](https://cefr-j.org).")
st.markdown("""
1. Sentence Analysis: Enter a single sentence to analyze its grammatical structure. The analyzer will identify grammartical items and their locations within the sentence, categorized by their CEFR level. The CEFRJ_id matches the ID in the CEFR-J Grammar Profile, which you can use to find more detailed information on the [CEFR-J resource pages] (https://cefr-j.org/download.html#cefrj_grammar).   
2. Text Analysis: Input a text with multiple sentences to receive a frequency analysis of CEFR grammatical items. The grammatical items are displayed in descending order of their CEFR level, from highest to lowest.  
NOTE: Please be aware that our analyzer uses the CEFR-J Grammar Profile, which currently covers levels A1, A2, B1, and B2. We do not provide analysis for CEFR levels C1 and C2.
""")


# Initialize session state for analysis results
if 'sentence_result' not in st.session_state:
    st.session_state.sentence_result = None
if 'text_result' not in st.session_state:
    st.session_state.text_result = None

# Create two columns for layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("Sentence Analysis")
    st.markdown("Input a single sentence to get its grammatical items and their spans.")
    sentence_input = st.text_area("Write your English sentence here:", key="sentence_area", height=200)

    if st.button("Analyze Sentence", key="analyze_sentence_btn"):
        if sentence_input:
            with st.spinner("Analyzing your sentence..."):
                st.session_state.sentence_result = analyze_sentence(sentence_input)
        else:
            st.warning("Please enter a sentence to begin.")

    if "sentence_result" in st.session_state:
        st.subheader("Sentence Analysis Results:")
        st.markdown(st.session_state.sentence_result, unsafe_allow_html=True)

with col2:
    st.subheader("Text Analysis")
    st.markdown("Input a multi-sentence text to get a frequency analysis of all grammatical items present in the text.")
    text_input = st.text_area("Write your English text here:", key="text_area", height=200)

    if st.button("Analyze Text", key="analyze_text_btn"):
        if text_input:
            with st.spinner("Analyzing your text..."):
                st.session_state.text_result = analyze_text(text_input)
        else:
            st.warning("Please enter some text to begin.")

    if "text_result" in st.session_state:
        st.subheader("Text Analysis Results:")
        st.markdown(st.session_state.text_result, unsafe_allow_html=True)
