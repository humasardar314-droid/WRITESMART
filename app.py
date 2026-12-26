
import streamlit as st

st.set_page_config(
    page_title="WriteSmart",
    page_icon="✍️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #f7f8fc;
}
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #26345c;
}
.subtitle {
    color: #68738b;
    font-size: 16px;
}
div.stButton > button {
    background: #5546c7;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 20px;
}
</style>
""", unsafe_allow_html=True)

if "text" not in st.session_state:
    st.session_state.text = ""

st.sidebar.title("✍️ WriteSmart")
st.sidebar.caption("Your English Writing Companion")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Writing Lab", "Grammar Practice",
     "Vocabulary Builder", "About"]
)

if page == "Dashboard":
    st.markdown('<p class="main-title">Welcome to WriteSmart</p>',
                unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Write better. Learn faster. Communicate confidently.</p>',
                unsafe_allow_html=True)

    st.divider()
    st.subheader("Your Writing Toolkit")

    c1, c2, c3 = st.columns(3)
    c1.metric("Writing Tools", "06")
    c2.metric("Learning Modules", "03")
    c3.metric("Your Workspace", "Ready")

    st.subheader("Explore WriteSmart")
    a, b = st.columns(2)

    with a:
        st.info("✍️ Writing Lab\n\nImprove your English writing.")
        st.info("📚 Vocabulary Builder\n\nExplore better words and expressions.")

    with b:
        st.info("🔎 Grammar Checker\n\nIdentify and correct common mistakes.")
        st.info("🎯 Grammar Practice\n\nTest your English knowledge.")

elif page == "Writing Lab":
    st.title("✍️ Writing Lab")
    st.write("Write, edit and improve your English.")

    st.session_state.text = st.text_area(
        "Enter your paragraph",
        value=st.session_state.text,
        height=250,
        placeholder="Start writing here..."
    )

    words = len(st.session_state.text.split())
    sentences = len([
        s for s in st.session_state.text.split(".") if s.strip()
    ])

    c1, c2 = st.columns(2)
    c1.metric("Word Count", words)
    c2.metric("Sentence Count", sentences)

    if st.button("Clear Writing"):
        st.session_state.text = ""
        st.rerun()

    st.caption("Grammar analysis and writing suggestions will be added in the next development stage.")

elif page == "Grammar Practice":
    st.title("🎯 Grammar Practice")
    st.write("Test your knowledge of English grammar.")

    answer = st.radio(
        "Choose the correct sentence:",
        ["She go to college.",
         "She goes to college.",
         "She going to college."]
    )

    if st.button("Check Answer"):
        if answer == "She goes to college.":
            st.success("Correct! She takes a singular verb.")
        else:
            st.error("Not quite. Remember subject-verb agreement.")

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
    st.write("""
    WriteSmart is an English writing and learning platform
    designed for students and general users.

    Our goal is to help users improve grammar, vocabulary,
    sentence structure and communication skills.
    """)
    st.caption("WriteSmart | Prototype Version 1.0")
