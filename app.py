import streamlit as st
import re
from collections import Counter
from supabase import create_client

# ---------------- PAGE SETTINGS ----------------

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


# ---------------- SUPABASE CONNECTION ----------------

@st.cache_resource
def get_supabase_client():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


try:
    supabase = get_supabase_client()
except Exception:
    st.error(
        "Supabase connection failed. Please check "
        "SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets."
    )
    st.stop()


# ---------------- SESSION MANAGEMENT ----------------

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user = None


# ---------------- AUTHENTICATION ----------------

def show_authentication():

    st.title("✍️ Welcome to WriteSmart")
    st.subheader("Your English Writing Companion")

    signup_tab, login_tab = st.tabs(
        ["Create Account", "Login"]
    )

    with signup_tab:

        st.markdown("### Create your free account")

        with st.form("signup_form"):

            name = st.text_input("Your Name")
            email = st.text_input("Email Address")
            password = st.text_input(
                "Password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Create Account"
            )

        if signup_button:

            if not name.strip() or not email.strip() or not password:
                st.warning("Please complete all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    result = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password,
                        "options": {
                            "data": {
                                "full_name": name.strip()
                            }
                        }
                    })

                    if result.session:
                        st.session_state.access_token = (
                            result.session.access_token
                        )
                        st.session_state.refresh_token = (
                            result.session.refresh_token
                        )
                        st.session_state.user = {
                            "id": result.user.id,
                            "email": result.user.email,
                            "name": name.strip()
                        }

                        st.success("Account created successfully!")
                        st.rerun()

                    else:
                        st.success(
                            "Account created. Please check your email "
                            "and confirm your account, then log in."
                        )

                except Exception:
                    st.error(
                        "Account could not be created. "
                        "This email may already be registered."
                    )

    with login_tab:

        st.markdown("### Login to your account")

        with st.form("login_form"):

            login_email = st.text_input(
                "Email Address",
                key="login_email"
            )

            login_password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            login_button = st.form_submit_button("Login")

        if login_button:

            try:
                result = supabase.auth.sign_in_with_password({
                    "email": login_email.strip(),
                    "password": login_password
                })

                st.session_state.access_token = (
                    result.session.access_token
                )
                st.session_state.refresh_token = (
                    result.session.refresh_token
                )
                st.session_state.user = {
                    "id": result.user.id,
                    "email": result.user.email
                }

                st.success("Login successful!")
                st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check your email and password. "
                    "If you recently registered, confirm your email first."
                )


# ---------------- HELPER FUNCTIONS ----------------

def word_count(text):
    return len(text.split())


def count_sentences(text):
    return len([
        sentence
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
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
                pattern,
                replacement,
                corrected,
                count=1,
                flags=re.IGNORECASE
            )

    repeated = re.findall(
        r"\b(\w+)\s+\1\b",
        corrected,
        re.IGNORECASE
    )

    for word in repeated:

        corrections.append({
            "wrong": word + " " + word,
            "right": word,
            "explanation": "Avoid unnecessary repeated words."
        })

        corrected = re.sub(
            r"\b" + re.escape(word) + r"\s+" + re.escape(word) + r"\b",
            word,
            corrected,
            count=1,
            flags=re.IGNORECASE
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
        sentence.strip()
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    if not words:
        return feedback, suggestions

    average = len(words) / max(len(sentences), 1)

    if average < 8:
        feedback.append(
            "Your sentences are relatively short. "
            "Try combining related ideas where appropriate."
        )

    elif average > 25:
        feedback.append(
            "Your sentences are quite long. "
            "Consider dividing complex sentences for clarity."
        )

    else:
        feedback.append(
            "Your average sentence length is moderate."
        )

    counts = Counter(words)

    common_words = {
        "the", "is", "am", "are", "was", "were",
        "a", "an", "to", "of", "in", "and", "it"
    }

    repeated = [
        word for word, count in counts.most_common()
        if count >= 4
        and word not in common_words
        and len(word) > 3
    ]

    if repeated:
        suggestions.append(
            "Frequently repeated words: "
            + ", ".join(repeated)
            + ". Consider using suitable alternatives."
        )

    else:
        feedback.append(
            "No excessive repetition of content words was detected."
        )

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

    for phrase, alternatives in vocabulary.items():

        if re.search(
            r"\b" + re.escape(phrase) + r"\b",
            text.lower()
        ):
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

        if re.search(
            r"\b" + re.escape(informal) + r"\b",
            text.lower()
        ):
            suggestions.append(
                f"For formal writing, consider '{formal}' "
                f"instead of '{informal}'."
            )

    connectors = [
        "however", "therefore", "moreover",
        "furthermore", "consequently",
        "in addition", "for example"
    ]

    used_connectors = [
        item for item in connectors
        if item in text.lower()
    ]

    if not used_connectors:
        suggestions.append(
            "Where appropriate, use connectors such as "
            "however, moreover, therefore and furthermore."
        )

    else:
        feedback.append(
            "Connectors detected: " + ", ".join(used_connectors)
        )

    feedback.append(
        f"Your writing contains {len(words)} words "
        f"and {len(sentences)} sentences."
    )

    return feedback, suggestions


# ---------------- ACADEMIC WRITING OUTLINE ----------------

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
    # ---------------- SIGNUP / LOGIN SCREEN ----------------

if not st.session_state.user:

    st.title("✍️ Welcome to WriteSmart")
    st.subheader("Create an account or log in to continue")

    signup_tab, login_tab = st.tabs(
        ["Create Account", "Login"]
    )

    with signup_tab:

        with st.form("new_signup_form"):

            name = st.text_input("Your Name")
            email = st.text_input("Email Address")
            password = st.text_input(
                "Password",
                type="password"
            )
            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submit_signup = st.form_submit_button(
                "Create Account"
            )

        if submit_signup:

            if not name.strip() or not email.strip() or not password:
                st.warning("Please complete all fields.")

            elif password != confirm:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    result = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password,
                        "options": {
                            "data": {
                                "full_name": name.strip()
                            }
                        }
                    })

                    if result.session:

                        st.session_state.access_token = (
                            result.session.access_token
                        )

                        st.session_state.refresh_token = (
                            result.session.refresh_token
                        )

                        st.session_state.user = {
                            "id": result.user.id,
                            "email": result.user.email
                        }

                        st.success("Account created successfully!")
                        st.rerun()

                    else:
                        st.success(
                            "Account created! Please check your email "
                            "to confirm your account, then log in."
                        )

                except Exception:
                    st.error(
                        "Account creation failed. "
                        "Please check your details or try another email."
                    )

    with login_tab:

        with st.form("existing_login_form"):

            email = st.text_input(
                "Email Address",
                key="existing_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="existing_password"
            )

            submit_login = st.form_submit_button("Login")

        if submit_login:

            try:
                result = supabase.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })

                st.session_state.access_token = (
                    result.session.access_token
                )

                st.session_state.refresh_token = (
                    result.session.refresh_token
                )

                st.session_state.user = {
                    "id": result.user.id,
                    "email": result.user.email
                }

                st.success("Login successful!")
                st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check your email and password. "
                    "Confirm your email if you have just registered."
                )

    st.stop()


# ---------------- LOGGED-IN USER ----------------

current_user = st.session_state.user


def save_writing(title, original, corrected, errors):

    supabase.table("writing_history").insert({
        "user_id": current_user["id"],
        "title": title,
        "original_text": original,
        "corrected_text": corrected,
        "word_count": word_count(original),
        "error_count": errors
    }).execute()


# ---------------- SIDEBAR ----------------

st.sidebar.title("✍️ WriteSmart")
st.sidebar.caption("Your English Writing Companion")

st.sidebar.write(
    "Logged in as: " + current_user["email"]
)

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

if st.sidebar.button("Logout"):

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "user",
        "access_token",
        "refresh_token",
        "last_writing",
        "last_improvement"
    ]:
        st.session_state.pop(key, None)

    st.rerun()


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("Welcome to WriteSmart")

    st.subheader(
        "Write better. Learn faster. Communicate confidently."
    )

    st.write(
        "An English writing and learning platform "
        "for students and general users."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Writing Tools", "06")
    c2.metric("Learning Modules", "03")
    c3.metric("Version", "4.0")

    st.divider()

    st.subheader("Explore Your Writing Toolkit")

    a, b = st.columns(2)

    with a:
        st.info(
            "✍️ Writing Lab\n\nCheck common grammar mistakes."
        )

        st.info(
            "✨ Writing Improvement\n\n"
            "Improve clarity, vocabulary and style."
        )

        st.info(
            "📚 Vocabulary Builder\n\n"
            "Explore useful English expressions."
        )

    with b:
        st.info(
            "🎓 Academic Writing Assistant\n\n"
            "Plan essays and research assignments."
        )

        st.info(
            "🎯 Grammar Practice\n\n"
            "Test your English grammar."
        )

        st.info(
            "🗂️ My Writing History\n\n"
            "Access your saved writing."
        )

    st.caption(
        "Select a tool from the navigation menu to begin."
    )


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

            st.session_state.last_writing = {
                "original": text,
                "corrected": corrected,
                "errors": len(errors)
            }

            st.subheader("Analysis Results")

            if errors:

                st.warning(
                    f"{len(errors)} basic issue(s) found."
                )

                for item in errors:

                    st.write(
                        "**Original:** " + item["wrong"]
                    )

                    st.write(
                        "**Suggestion:** " + item["right"]
                    )

                    st.caption(item["explanation"])

            else:

                st.success(
                    "No mistakes detected by the basic checker."
                )

            st.subheader("Corrected Version")

            st.text_area(
                "Suggested writing",
                value=corrected,
                height=150
            )

            st.download_button(
                "Download Corrected Text",
                corrected,
                file_name="writesmart_corrected.txt"
            )

            st.caption(
                "This prototype checks selected common patterns only. "
                "It is not a complete grammar checker."
            )

    if st.session_state.get("last_writing"):

        if st.button("Save This Writing to My History"):

            try:

                record = st.session_state.last_writing

                save_writing(
                    "Writing Lab Check",
                    record["original"],
                    record["corrected"],
                    record["errors"]
                )

                st.success("Your writing has been saved!")

                st.session_state.pop("last_writing", None)

            except Exception:
                st.error(
                    "Could not save writing. Please try again."
                )


# ---------------- WRITING IMPROVEMENT ----------------

elif page == "Writing Improvement":

    st.title("✨ Writing Improvement")

    st.write(
        "Analyze your writing and receive suggestions "
        "to improve vocabulary, sentence structure and clarity."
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

            average = (
                word_count(text) /
                max(count_sentences(text), 1)
            )

            c3.metric(
                "Average Words per Sentence",
                round(average, 1)
            )

            st.divider()

            st.subheader("Positive Feedback")

            for item in feedback:
                st.success(item)

            st.subheader("Improvement Suggestions")

            if suggestions:

                for item in suggestions:
                    st.info(item)

            else:

                st.success(
                    "No additional suggestions from the current rules."
                )

            st.caption(
                "Suggestions are rule-based and should be reviewed "
                "according to your intended meaning."
            )

            st.session_state.last_improvement = text

    if st.session_state.get("last_improvement"):

        if st.button("Save Analysis to My History"):

            try:

                save_writing(
                    "Writing Improvement Analysis",
                    st.session_state.last_improvement,
                    None,
                    0
                )

                st.success("Your analysis has been saved!")

                st.session_state.pop(
                    "last_improvement",
                    None
                )

            except Exception:
                st.error(
                    "Could not save analysis. Please try again."
                )


# ---------------- ACADEMIC WRITING ASSISTANT ----------------

elif page == "Academic Writing Assistant":

    st.title("🎓 Academic Writing Assistant")

    st.write(
        "Plan and organize your academic writing "
        "with a structured writing guide."
    )

    topic = st.text_input(
        "Enter your topic",
        placeholder="Example: Importance of English Language"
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
                topic,
                writing_type,
                level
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

    answer = st.radio(
        "Choose the correct sentence:",
        [
            "She go to college.",
            "She goes to college.",
            "She going to college."
        ]
    )

    if st.button("Check Answer"):

        if answer == "She goes to college.":

            st.success(
                "Correct! 'She' takes the singular verb 'goes'."
            )

        else:

            st.error(
                "Try again. Remember subject-verb agreement."
            )


# ---------------- VOCABULARY BUILDER ----------------

elif page == "Vocabulary Builder":

    st.title("📚 Vocabulary Builder")

    vocabulary = {
        "Happy": "Delighted, joyful, cheerful",
        "Important": "Significant, essential, crucial",
        "Good": "Excellent, beneficial, effective",
        "Bad": "Harmful, poor, undesirable",
        "Beautiful": "Attractive, elegant, appealing",
        "Show": "Demonstrate, illustrate, indicate",
        "Help": "Assist, support, facilitate",
        "Think": "Consider, believe, reflect"
    }

    for word, alternatives in vocabulary.items():

        st.write(
            f"**{word}** → {alternatives}"
        )


# ---------------- MY WRITING HISTORY ----------------

elif page == "My Writing History":

    st.title("🗂️ My Writing History")

    st.write(
        "Your saved writing and analyses appear here."
    )

    try:

        history_result = (
            supabase.table("writing_history")
            .select(
                "id, created_at, title, original_text, "
                "corrected_text, word_count, error_count"
            )
            .eq("user_id", current_user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        records = history_result.data or []

        if not records:

            st.info(
                "You have not saved any writing yet. "
                "Use Writing Lab or Writing Improvement to save your work."
            )

        else:

            for record in records:

                heading = record.get("title") or "Saved writing"

                with st.expander(
                    f"{heading} — {record.get('created_at', '')}"
                ):

                    st.caption(
                        f"Words: {record.get('word_count', 0)} | "
                        f"Detected issues: {record.get('error_count', 0)}"
                    )

                    st.markdown("**Original Writing**")

                    st.text_area(
                        "Original text",
                        value=record.get("original_text") or "",
                        height=120,
                        key=f"original_{record['id']}",
                        disabled=True
                    )

                    if record.get("corrected_text"):

                        st.markdown("**Suggested Version**")

                        st.text_area(
                            "Suggested version",
                            value=record["corrected_text"],
                            height=120,
                            key=f"corrected_{record['id']}",
                            disabled=True
                        )

                    if st.button(
                        "Delete This Record",
                        key=f"delete_{record['id']}"
                    ):

                        supabase.table("writing_history").delete().eq(
                            "id", record["id"]
                        ).eq(
                            "user_id", current_user["id"]
                        ).execute()

                        st.success("Record deleted.")
                        st.rerun()

    except Exception:
        st.error(
            "Could not load writing history. "
            "Please check your database connection and permissions."
        )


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
        "To make English writing support accessible, "
        "practical and educational."
    )

    st.caption(
        "WriteSmart Version 4.0 | Account-enabled prototype"
    )
