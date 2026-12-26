
import streamlit as st
import re

st.set_page_config(
    page_title="WriteSmart",
    page_icon="✍️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background:#f7f8fc;}
h1,h2,h3 {color:#29345c;}
div.stButton > button {
    background:#5546c7;
    color:white;
    border-radius:9px;
    border:none;
}
</style>
""", unsafe_allow_html=True)

def check_grammar(text):
    corrections = []
    corrected = text

    rules = [
        (r"\bI goes\b", "I go", "Use 'go' with I."),
        (r"\bShe go\b", "She goes", "Use 'goes' with she."),
        (r"\bHe go\b", "He goes", "Use 'goes' with he."),
        (r"\bThey was\b", "They were", "Use 'were' with they."),
        (r"\bWe was\b", "We were", "Use 'were' with we."),
        (r"\bShe have\b", "She has", "Use 'has' with she."),
        (r"\bHe have\b", "He has", "Use 'has' with he."),
        (r"\bI is\b", "I am", "Use 'am' with I."),
        (r"\bThey is\b", "They are", "Use 'are' with they."),
        (r"\bHe don't\b", "He doesn't", "Use 'doesn't' with he."),
        (r"\bShe don't\b", "She doesn't", "Use 'doesn't' with she."),
        (r"\bEnglish are\b", "English is", "English is a singular subject."),
    ]

    for pattern, replacement, explanation in rules:
        if re.search(pattern, corrected, re.IGNORECASE):
            corrections.append({
                "wrong": re.search(pattern, corrected, re.IGNORECASE).group(),
                "right": replacement,
                "explanation": explanation
            })
            corrected = re.sub(
                pattern, replacement, corrected,
                flags=re.IGNORECASE
            )

    # Repeated words
    repeated = re.findall(
        r"\b(\w+)\s+\1\b", corrected, re.IGNORECASE
    )
    for word in repeated:
        corrections.append({
            "wrong": word + " " + word,
            "right": word,
            "explanation": "Avoid unnecessary repeated words."
        })
        corrected = re.sub(
            r"\b" + re.escape(word) + r"\s+" + re.escape(word) + r"\b",
            word, corrected, count=1, flags=re.IGNORECASE
        )

    # Capitalization
    if corrected and corrected[0].islower():
        corrections.append({
            "wrong": corrected[0],
            "right": corrected[0].upper(),
            "explanation": "Start a sentence with a capital letter."
        })
        corrected = corrected[0].upper() + corrected[1:]

    # Final punctuation
    if corrected and corrected[-1] not in ".!?":
        corrections.append({
            "wrong": "Missing punctuation",
            "right": ".",
            "explanation": "Add punctuation at the end."
        })
        corrected += "."

    return corrected, corrections


st.sidebar.title("✍️ WriteSmart")
st.sidebar.caption("Your English Writing Companion")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Writing Lab", "Grammar Practice",
     "Vocabulary Builder", "About"]
)

st.sidebar.divider()
st.sidebar.caption("Prototype Version 2.0")

if page == "Dashboard":
    st.title("Welcome to WriteSmart")
    st.write("Write better. Learn faster. Communicate confidently.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Writing Tools", "06")
    c2.metric("Learning Modules", "03")
    c3.metric("Version", "2.0")

    st.subheader("Explore Your Writing Toolkit")
    st.info("✍️ Writing Lab — Check and improve your writing.")
    st.info("📚 Vocabulary Builder — Discover better words.")
    st.info("🎯 Grammar Practice — Test your grammar knowledge.")

elif page == "Writing Lab":
    st.title("✍️ Writing Lab")
    st.write("Enter your English paragraph below.")

    text = st.text_area(
        "Your writing",
        height=250,
        placeholder="Start writing here..."
    )

    words = len(text.split())
    sentences = len([
        s for s in re.split(r"[.!?]+", text) if s.strip()
    ])

    c1, c2 = st.columns(2)
    c1.metric("Word Count", words)
    c2.metric("Sentence Count", sentences)

    if st.button("Check My Writing"):
        if not text.strip():
            st.warning("Please enter some writing first.")
        else:
            corrected, errors = check_grammar(text)

            st.subheader("Analysis Results")
            if errors:
                st.warning(f"{len(errors)} basic issue(s) found.")
                for item in errors:
                    st.write("**Original:** " + item["wrong"])
                    st.write("**Suggestion:** " + item["right"])
                    st.caption(item["explanation"])
            else:
                st.success("No mistakes detected by the basic checker.")

            st.subheader("Corrected Version")
            st.text_area(
                "Suggested writing",
                value=corrected,
                height=180
            )

            st.download_button(
                "Download Corrected Text",
                corrected,
                file_name="writesmart_corrected.txt"
            )

            st.caption(
                "This prototype checks selected common patterns only. "
                "It is not a complete grammar or spelling checker."
            )

elif page == "Grammar Practice":
    st.title("🎯 Grammar Practice")
    answer = st.radio(
        "Choose the correct sentence:",
        ["She go to college.",
         "She goes to college.",
         "She going to college."]
    )
    if st.button("Check Answer"):
        if answer == "She goes to college.":
            st.success("Correct! Great work.")
        else:
            st.error("Try again. Remember subject-verb agreement.")

elif page == "Vocabulary Builder":
    st.title("📚 Vocabulary Builder")
    vocabulary = {
        "Happy": "Delighted, joyful, cheerful",
        "Important": "Significant, essential, crucial",
        "Good": "Excellent, beneficial, effective",
        "Bad": "Harmful, poor, undesirable",
        "Beautiful": "Attractive, elegant, appealing"
    }
    for word, alternatives in vocabulary.items():
        st.write(f"**{word}** → {alternatives}")

elif page == "About":
    st.title("About WriteSmart")
    st.write(
        "WriteSmart is an English writing and learning "
        "platform for students and general users."
    )
    st.write("Our aim is to improve grammar, vocabulary and writing skills.")
