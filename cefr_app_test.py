# app.py
import streamlit as st
import requests
import os

# The URL of your local server's analysis endpoint
# Define your API URLs for each analysis type

# Get the backend API URL from an environment variable.
# Use a default for local testing.

#BACKEND_URL = "https://cganalyzer-backend-617768269932.asia-northeast1.run.app"
BACKEND_URL = "http://localhost:8080/"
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

if "analysis_mode" not in st.session_state:
    st.session_state.analysis_mode = "Sentence Analysis" # Set the default mode

st.set_page_config(page_title="CEFR-based Grammatical Level Analyzer", layout="wide")

st.title("CEFR-based Grammatical Level Analyzer")
st.markdown("The CEFR Grammar Analyzer is an application that analyzes English sentences and identifies the CEFR level of their grammatical items, using the [CEFR-J Grammar Profile](https://cefr-j.org).")
st.markdown("""
1. Sentence Analysis: Enter a single sentence to analyze its grammatical structure. The analyzer will identify grammartical items and their locations within the sentence, categorized by their CEFR level. The CEFRJ_id matches the ID in the CEFR-J Grammar Profile, which you can use to find more detailed information on the [CEFR-J resource pages] (https://cefr-j.org/download.html#cefrj_grammar).   
2. Text Analysis: Enter a text with multiple sentences. The analyzer will provide an analysis for each sentence in a separate row; each word is marked by the CEFR level of the grammatical item that starts from that specific word. A1 is Yellow, A2 is Green, B1 is Pink, and B2 is Red. If no grammatical item starts from a word, that word will not be marked by any color.
3. Please be aware that our analyzer uses the CEFR-J Grammar Profile, which currently covers levels A1, A2, B1, and B2. We do not provide analysis for CEFR levels C1 and C2.
4. Please note that we provide both CEFR Level and CEFR Range in sentence analysis. CEFR Ranges are the CEFR-J Levels, as presented in the document found at https://cefr-j.org/PDF/sympo2020/CEFRJGP_TEACHERS.pdf. In this document, each CEFR Level is sub-classified into 1, 2, and 3 (e.g., A1.1, A1.2, A1.3; 1 is the lower level, while 3 is the upper level). Some grammatical expressions are rather aligned with a wide range (e.g., CEFRJ-ID 55 phrasal verbs range from A1.1 to B2.2). We used the upper level without the sub-classification for the CEFR-Level. However, we only provide CEFR Level in text analysis for a concise display.
5. [Aknowledgement] The regular expressions used in this program originated from the CEFR-J Grammar Profile project. We thank the Yukio Tono Laboratory at the Tokyo University of Foreign Studies for sharing this valuable resource.
""")

# 2. Use st.radio to get the user's selection
# The widget's value updates st.session_state.analysis_mode directly.
selected_mode = st.radio(
    "Select Analysis Mode:",
    ("Sentence Analysis", "Text Analysis"),
    key="mode_selector", # Use a key for the widget
    horizontal=True
)

# 3. Update the session state (optional, but good practice if not using the 'key' argument)
# Since you used the 'key' argument above, the session state is updated automatically.
# However, you can still assign the returned value to the session state variable
# to be explicit about what the current selection is.
st.session_state.analysis_mode = selected_mode

st.divider()


# 4. Access the selection for conditional rendering
st.write(f"The current mode selected is: **{st.session_state.analysis_mode}**")



# 5. & 6. Conditional Rendering based on the selected mode
# Only the relevant UI for the chosen mode is displayed.

# --- SENTENCE ANALYSIS MODE ---
if st.session_state.analysis_mode == "Sentence Analysis":
    st.subheader("Sentence Analysis")

    # Text box for sentence
    sentence_input = st.text_area(
        "Write your English sentence here:",
        key="sentence_area",
        height=150,
        placeholder="e.g., This is my test sentence."
    )

    # Submission button
    if st.button("Analyze Sentence", key="analyze_sentence_btn"):
        if sentence_input:
            # Clear text result from session state if switching from text mode
            if "text_result" in st.session_state:
                del st.session_state.text_result

            with st.spinner("Analyzing your sentence..."):
                # Call your specific analysis function
                st.session_state.sentence_result = analyze_sentence(sentence_input)
                # Rerun the script to display results immediately after analysis
                st.rerun()
        else:
            st.warning("Please enter a sentence to begin.")

    # Display results
    if "sentence_result" in st.session_state:
        st.divider()
        st.subheader("Sentence Analysis Results:")
        # Use a container or expander for cleaner result display
        st.markdown(st.session_state.sentence_result, unsafe_allow_html=True)


# --- TEXT ANALYSIS MODE ---
elif st.session_state.analysis_mode == "Text Analysis":
    st.subheader("Text Analysis")
    st.markdown("Input a **multi-sentence text** to get a frequency analysis of all grammatical items.")

    # Text box for text
    text_input = st.text_area(
        "Write your English text here:",
        key="text_area",
        height=150,
        placeholder="Type a paragraph or more here..."
    )

    # Submission button
    if st.button("Analyze Text", key="analyze_text_btn"):
        if text_input:
            # Clear sentence result from session state if switching from sentence mode
            if "sentence_result" in st.session_state:
                del st.session_state.sentence_result

            with st.spinner("Analyzing your text..."):
                # Call your specific analysis function
                st.session_state.text_result = analyze_text(text_input)
                # Rerun the script to display results immediately after analysis
                st.rerun()
        else:
            st.warning("Please enter some text to begin.")

    # Display results
    if "text_result" in st.session_state:
        st.divider()
        st.subheader("Text Analysis Results:")
        # Use a container or expander for cleaner result display
        st.markdown(st.session_state.text_result, unsafe_allow_html=True)
