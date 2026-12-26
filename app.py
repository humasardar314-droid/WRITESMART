
import streamlit as st
import re
from collections import Counter
from datetime import datetime

st.set_page_config(
    page_title="WriteSmart",
    page_icon="✍️",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f7f8fc;
}
h1, h2, h3 {
    color: #29345c;
}
section[data-testid="stSidebar"] {
    background-color: #eef0fa;
}
div.stButton > button {
    background-color: #5546c7;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 9px 18px;
}
div.stButton > button:hover {
    background-color: #4033a3;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION HISTORY ----------------

if "writing_history" not in st.session_state:
    st.session_state.writing_history = []


def save_history(title, original, corrected, errors):
    st.session_state.writing_history.insert(0, {
        "title": title,
        "original": original,
        "corrected": corrected,
        "errors": errors,
        "words": len(original.split()),
        "date": datetime.now().strftime("%d %b %Y, %I:%M %p")
    })


# ---------------- BASIC FUNCTIONS ----------------

def word_count(text):
    return len(text.split())


def count_sentences(text):
    return len([
        s for s in re.split(r"[.!?]+", text)
        if s.strip()
    ])


# ---------------- GRAMMAR CHECKER ----------------

def check_grammar(text):
    corrected = text
    corrections = []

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
        (r"\bEnglish are\b", "English is", "English is a singular subject.")
    ]

    for pattern, replacement, explanation in rules:
        match = re.search(pattern, corrected, re.IGNORECASE)

        if match:
            corrections.append({
                "wrong": match.group(),
                "right": replacement,
                "explanation": explanation
            })

            corrected = re.sub(
                pattern, replacement, corrected,
                count=1, flags=re.IGNORECASE
            )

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

    if corrected and corrected[0].islower():
        corrections.append({
            "wrong": corrected[0],
            "right": corrected[0].upper(),
            "explanation": "Start a sentence with a capital letter."
        })
        corrected = corrected[0].upper() + corrected[1:]

    if corrected and corrected[-1] not in ".!?":
        corrections.append({
            "wrong": "Missing punctuation",
            "right": ".",
            "explanation": "Add punctuation at the end."
        })
        corrected += "."

    return corrected, corrections


# ---------------- WRITING IMPROVEMENT ----------------

def analyze_writing(text):
    feedback = []
    suggestions = []

    words = re.findall(r"\b[\w']+\b", text.lower())
    sentences = [
        s.strip() for s in re.split(r"[.!?]+", text)
        if s.strip()
    ]

    if not words:
        return feedback, suggestions

    average = len(words) / max(len(sentences), 1)

    if average < 8:
        feedback.append(
            "Your sentences are relatively short. Combine related ideas where appropriate."
        )
    elif average > 25:
        feedback.append(
            "Your sentences are quite long. Divide complex sentences for clarity."
        )
    else:
        feedback.append("Your average sentence length is moderate.")

    counts = Counter(words)

    common_words = {
        "the", "is", "am", "are", "was", "were",
        "a", "an", "to", "of", "in", "and", "it"
    }

    repeated = [
        word for word, count in counts.most_common()
        if count >= 4 and word not in common_words and len(word) > 3
    ]

    if repeated:
        suggestions.append(
            "Frequently repeated words: " + ", ".join(repeated)
            + ". Consider suitable alternatives."
        )
    else:
        feedback.append("No excessive repetition of content words was detected.")

    vocabulary = {
        "very good": "excellent / effective",
        "very bad": "extremely harmful / undesirable",
        "a lot of": "numerous / considerable",
        "good": "beneficial / effective / valuable",
        "bad": "poor / harmful / undesirable",
        "big": "significant / substantial",
        "small": "minor / limited",
        "get": "obtain / receive / acquire",
        "show": "demonstrate / illustrate",
        "thing": "aspect / factor / element"
    }

    lower_text = text.lower()

    for phrase, alternatives in vocabulary.items():
        if re.search(r"\b" + re.escape(phrase) + r"\b", lower_text):
            suggestions.append(
                f"Instead of '{phrase}', consider: {alternatives}."
            )

    informal_words = {
        "can't": "cannot",
        "won't": "will not",
        "don't": "do not",
        "doesn't": "does not",
        "isn't": "is not",
        "it's": "it is",
        "wanna": "want to",
        "gonna": "going to"
    }

    for informal, formal in informal_words.items():
        if re.search(r"\b" + re.escape(informal) + r"\b", lower_text):
            suggestions.append(
                f"For formal writing, consider '{formal}' instead of '{informal}'."
            )

    connectors = [
        "however", "therefore", "moreover",
        "furthermore", "consequently",
        "in addition", "for example"
    ]

    used = [item for item in connectors if item in lower_text]

    if not used:
        suggestions.append(
            "Use suitable connectors such as however, moreover, therefore and furthermore."
        )
    else:
        feedback.append("Connectors detected: " + ", ".join(used))

    feedback.append(
        f"Your writing contains {len(words)} words and {len(sentences)} sentences."
    )

    return feedback, suggestions


# ---------------- ACADEMIC WRITING ----------------

def create_academic_outline(topic, writing_type, level):

    if writing_type == "Essay":
        sections = {
            "Introduction": [
                "Introduce the topic and provide background.",
                "Explain why the topic is important.",
                "Present a clear thesis statement."
            ],
            "Body Paragraph 1": [
                "Present the first main argument.",
                "Provide explanation and supporting evidence.",
                "Connect the argument to your thesis."
            ],
            "Body Paragraph 2": [
                "Discuss the second main argument.",
                "Include relevant examples or research."
            ],
            "Body Paragraph 3": [
                "Present another relevant perspective.",
                "Discuss implications or limitations."
            ],
            "Conclusion": [
                "Summarize the main arguments.",
                "Restate the central argument.",
                "Provide a concluding statement."
            ]
        }

    elif writing_type == "Research Assignment":
        sections = {
            "Introduction": [
                "Introduce the research topic.",
                "Provide background information.",
                "Explain the research problem."
            ],
            "Research Objectives": [
                "List the main aims of the study."
            ],
            "Research Questions": [
                "Write focused questions that guide the study."
            ],
            "Literature Review": [
                "Discuss relevant previous research.",
                "Compare findings and identify research gaps."
            ],
            "Discussion": [
                "Organize and interpret relevant findings.",
                "Connect the discussion with previous research."
            ],
            "Conclusion": [
                "Summarize key points and implications."
            ]
        }

    elif writing_type == "Paragraph":
        sections = {
            "Topic Sentence": [
                "Introduce the central idea of the paragraph."
            ],
            "Supporting Sentences": [
                "Explain the main idea.",
                "Provide relevant examples or evidence."
            ],
            "Concluding Sentence": [
                "End the paragraph with a clear final thought."
            ]
        }

    else:
        sections = {
            "Opening": [
                "Introduce the subject and its purpose."
            ],
            "Main Discussion": [
                "Explain the key points.",
                "Provide examples and supporting information."
            ],
            "Closing": [
                "Summarize the main message."
            ]
        }

    result = f"# {writing_type}: {topic}\n\n"
    result += f"Academic level: {level}\n\n"

    for heading, points in sections.items():
        result += f"## {heading}\n"
        for point in points:
            result += f"- {point}\n"
        result += "\n"

    return result


# ---------------- SIDEBAR ----------------

st.sidebar.title("✍️ WriteSmart")
st.sidebar.caption("Your English Writing Companion")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Writing Lab",
        "Writing Improvement",
        "Academic Writing Assistant",
        "Grammar Practice",
        "Vocabulary Builder",
        "My Writing History",
        "About"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Version 5.0 | Public Access")
st.sidebar.caption("Write better. Learn faster.")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("Welcome to WriteSmart")
    st.subheader("Write better. Learn faster. Communicate confidently.")

    st.write(
        "An English writing and learning platform for students and general users."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Writing Tools", "06")
    c2.metric("Learning Modules", "03")
    c3.metric("Saved Sessions", len(st.session_state.writing_history))

    st.divider()
    st.subheader("Explore Your Writing Toolkit")

    a, b = st.columns(2)

    with a:
        st.info("✍️ **Writing Lab**\n\nCheck common grammar mistakes.")
        st.info("✨ **Writing Improvement**\n\nImprove clarity, vocabulary and style.")
        st.info("📚 **Vocabulary Builder**\n\nExplore useful English expressions.")

    with b:
        st.info("🎓 **Academic Writing Assistant**\n\nPlan essays and research assignments.")
        st.info("🎯 **Grammar Practice**\n\nTest your English grammar.")
        st.info("🗂️ **My Writing History**\n\nReview work saved in this session.")

    st.caption("Select a tool from the navigation menu to begin.")


# ---------------- WRITING LAB ----------------

elif page == "Writing Lab":

    st.title("✍️ Writing Lab")
    st.write("Write and check your English.")

    text = st.text_area(
        "Enter your paragraph",
        height=240,
        placeholder="Start writing here..."
    )

    c1, c2 = st.columns(2)
    c1.metric("Word Count", word_count(text))
    c2.metric("Sentence Count", count_sentences(text))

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
                height=150,
                key="corrected_output"
            )

            st.download_button(
                "Download Corrected Text",
                corrected,
                file_name="writesmart_corrected.txt"
            )

            if st.button("Save to My Writing History"):
                save_history(
                    "Writing Lab Check",
                    text,
                    corrected,
                    len(errors)
                )
                st.success("Writing saved for this session.")

            st.caption(
                "This prototype checks selected common patterns only. "
                "It is not a complete grammar checker."
            )


# ---------------- WRITING IMPROVEMENT ----------------

elif page == "Writing Improvement":

    st.title("✨ Writing Improvement")

    st.write(
        "Analyze your writing and receive suggestions to improve vocabulary, "
        "sentence structure and clarity."
    )

    text = st.text_area(
        "Paste your English writing",
        height=250,
        placeholder="Enter an essay, paragraph or other text..."
    )

    if st.button("Analyze My Writing"):

        if not text.strip():
            st.warning("Please enter some writing first.")

        else:
            feedback, suggestions = analyze_writing(text)

            st.subheader("Writing Statistics")

            c1, c2, c3 = st.columns(3)
            c1.metric("Words", word_count(text))
            c2.metric("Sentences", count_sentences(text))

            avg = word_count(text) / max(count_sentences(text), 1)
            c3.metric("Average Words per Sentence", round(avg, 1))

            st.divider()
            st.subheader("Positive Feedback")

            for item in feedback:
                st.success(item)

            st.subheader("Improvement Suggestions")

            if suggestions:
                for item in suggestions:
                    st.info(item)
            else:
                st.success("No additional suggestions from the current rules.")

            if st.button("Save Analysis to My Writing History"):
                save_history(
                    "Writing Improvement Analysis",
                    text,
                    "",
                    0
                )
                st.success("Analysis saved for this session.")

            st.caption(
                "Suggestions are rule-based and should be reviewed "
                "according to your intended meaning."
            )


# ---------------- ACADEMIC WRITING ASSISTANT ----------------

elif page == "Academic Writing Assistant":

    st.title("🎓 Academic Writing Assistant")

    st.write(
        "Plan and organize your academic writing with a structured writing guide."
    )

    topic = st.text_input(
        "Enter your topic",
        placeholder="Example: The Importance of English Language"
    )

    writing_type = st.selectbox(
        "Select writing type",
        [
            "Essay",
            "Paragraph",
            "Research Assignment",
            "General Academic Writing"
        ]
    )

    level = st.selectbox(
        "Academic level",
        [
            "College",
            "Undergraduate / BS",
            "Advanced Academic"
        ]
    )

    if st.button("Generate Writing Outline"):

        if not topic.strip():
            st.warning("Please enter your topic.")

        else:
            outline = create_academic_outline(
                topic, writing_type, level
            )

            st.subheader("Your Academic Writing Plan")
            st.markdown(outline)

            st.download_button(
                "Download Academic Outline",
                outline,
                file_name="academic_writing_outline.md"
            )

    st.divider()
    st.subheader("Academic Writing Guidelines")

    with st.expander("How to write a strong introduction"):
        st.write(
            "Begin with the topic, provide relevant background, "
            "identify the focus and present a clear thesis statement."
        )

    with st.expander("How to develop body paragraphs"):
        st.write(
            "Use a clear topic sentence, explain the argument, "
            "provide credible evidence and connect it to your main idea."
        )

    with st.expander("How to write a conclusion"):
        st.write(
            "Summarize the central arguments, reinforce the thesis "
            "and provide a meaningful closing statement."
        )

    with st.expander("Academic writing style"):
        st.write(
            "Use clear, precise and formal language. Avoid unsupported "
            "claims, unnecessary repetition and informal expressions."
        )

    st.caption(
        "This tool creates a writing outline, not a complete research paper. "
        "Always verify sources and write your own evidence-based content."
    )


# ---------------- GRAMMAR PRACTICE ----------------

elif page == "Grammar Practice":

    st.title("🎯 Grammar Practice")
    st.write("Test your knowledge of English grammar.")

    questions = [
        {
            "question": "Choose the correct sentence:",
            "options": [
                "She go to college.",
                "She goes to college.",
                "She going to college."
            ],
            "answer": "She goes to college.",
            "explanation": "She takes the singular verb 'goes'."
        },
        {
            "question": "Choose the correct option: They ___ happy.",
            "options": ["is", "am", "are"],
            "answer": "are",
            "explanation": "Use 'are' with the subject 'they'."
        },
        {
            "question": "Choose the correct sentence:",
            "options": [
                "He have a book.",
                "He has a book.",
                "He having a book."
            ],
            "answer": "He has a book.",
            "explanation": "Use 'has' with he, she and it."
        },
        {
            "question": "What is the past tense of 'go'?",
            "options": ["Goed", "Gone", "Went"],
            "answer": "Went",
            "explanation": "The simple past form of 'go' is 'went'."
        },
        {
            "question": "Choose the correct article: ___ apple",
            "options": ["A", "An", "The"],
            "answer": "An",
            "explanation": "Use 'an' before a vowel sound."
        }
    ]

    for i, q in enumerate(questions):
        st.markdown(f"**Question {i+1}. {q['question']}**")

        selected = st.radio(
            "Select your answer",
            q["options"],
            key=f"grammar_q_{i}"
        )

        if st.button("Check", key=f"grammar_check_{i}"):
            if selected == q["answer"]:
                st.success("Correct! " + q["explanation"])
            else:
                st.error("Correct answer: " + q["answer"])
                st.info(q["explanation"])

        st.divider()


# ---------------- VOCABULARY BUILDER ----------------

elif page == "Vocabulary Builder":

    st.title("📚 Vocabulary Builder")
    st.write("Learn useful English vocabulary and alternatives.")

    vocabulary = {
        "Happy": "Delighted, joyful, cheerful",
        "Important": "Significant, essential, crucial",
        "Good": "Excellent, beneficial, effective",
        "Bad": "Harmful, poor, undesirable",
        "Beautiful": "Attractive, elegant, appealing",
        "Show": "Demonstrate, illustrate, indicate",
        "Help": "Assist, support, facilitate",
        "Think": "Consider, believe, reflect",
        "Difficult": "Challenging, complex, demanding",
        "Easy": "Simple, straightforward, effortless",
        "Start": "Begin, commence, initiate",
        "End": "Conclude, finish, terminate"
    }

    search_word = st.text_input("Search a word")

    for word, alternatives in vocabulary.items():
        if search_word.lower() in word.lower():
            st.info(f"**{word}** → {alternatives}")


# ---------------- MY WRITING HISTORY ----------------

elif page == "My Writing History":

    st.title("🗂️ My Writing History")

    st.write(
        "Your saved writing appears here during your current browser session."
    )

    records = st.session_state.writing_history

    if not records:
        st.info("No saved writing yet. Use Writing Lab or Writing Improvement.")
    else:
        for i, record in enumerate(records):
            with st.expander(
                f"{record['title']} — {record['date']}"
            ):
                st.caption(
                    f"Words: {record['words']} | "
                    f"Detected issues: {record['errors']}"
                )

                st.markdown("**Original writing**")
                st.text_area(
                    "Original",
                    record["original"],
                    height=120,
                    key=f"history_original_{i}",
                    disabled=True
                )

                if record["corrected"]:
                    st.markdown("**Suggested version**")
                    st.text_area(
                        "Corrected",
                        record["corrected"],
                        height=120,
                        key=f"history_corrected_{i}",
                        disabled=True
                    )

    if records and st.button("Clear My Session History"):
        st.session_state.writing_history = []
        st.success("Session history cleared.")
        st.rerun()


# ---------------- ABOUT ----------------

elif page == "About":

    st.title("About WriteSmart")

    st.write("""
    WriteSmart is an English writing and learning platform
    designed for students and general users.

    It aims to support users in developing their:

    - Grammar and sentence construction
    - Vocabulary and word choice
    - Academic writing skills
    - Writing clarity and organization
    - Independent English learning
    """)

    st.subheader("Our Mission")

    st.write(
        "To make English writing support accessible, practical and educational."
    )

    st.subheader("Important Information")

    st.write(
        "WriteSmart currently uses basic rule-based writing checks "
        "and academic templates. It does not replace a professional "
        "grammar checker or academic research."
    )

    st.caption("WriteSmart | Your English Writing Companion")
