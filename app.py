import os
import streamlit as st
import tempfile
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Gemini API key from Streamlit Cloud secrets if available
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

from ask import ask
from ingest import ingest_file


# ---------------- USERS ----------------

USERS = {
    "alice": {
        "password": "hr123",
        "departments": ["HR"],
        "role": "HR Employee"
    },
    "bob": {
        "password": "fin123",
        "departments": ["Finance"],
        "role": "Finance Employee"
    },
    "carol": {
        "password": "it123",
        "departments": ["IT"],
        "role": "IT Employee"
    },
    "admin": {
        "password": "admin123",
        "departments": ["HR", "Finance", "IT"],
        "role": "Administrator"
    }
}


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #f5f7fb;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #172554;
}

.subtitle {
    color: #64748b;
    font-size: 15px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    margin-bottom: 15px;
}

.metric-title {
    color: #64748b;
    font-size: 14px;
}

.metric-value {
    color: #172554;
    font-size: 28px;
    font-weight: 800;
}

.stButton button {
    border-radius: 9px;
    font-weight: 600;
    border: none;
}

.login-box {
    background: white;
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #e2e8f0;
}

section[data-testid="stSidebar"] {
    background-color: #172554;
}

section[data-testid="stSidebar"] * {
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# ---------------- LOGIN PAGE ----------------

def login_page():

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.markdown("<br><br>", unsafe_allow_html=True)

        st.markdown(
            "<h1 style='text-align:center;color:#172554;'>🧠 Enterprise AI</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<p style='text-align:center;color:#64748b;'>"
            "Knowledge Management Assistant"
            "</p>",
            unsafe_allow_html=True
        )

        st.markdown("---")

        username = st.text_input("Username", placeholder="Enter username")

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter password"
        )

        if st.button("Login →", use_container_width=True):

            user = USERS.get(username.strip().lower())

            if user and user["password"] == password:

                st.session_state.user = username.strip().lower()
                st.session_state.messages = []
                st.session_state.page = "Dashboard"

                st.rerun()

            else:
                st.error("Invalid username or password.")

        st.markdown(
            "<p style='text-align:center;color:#94a3b8;font-size:12px;'>"
            "Enterprise Knowledge Management System"
            "</p>",
            unsafe_allow_html=True
        )


# ---------------- DASHBOARD ----------------

def dashboard(user):

    st.markdown(
        "<div class='main-title'>Welcome to Enterprise AI 👋</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='subtitle'>Your intelligent company knowledge assistant.</div>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-title">Your Role</div>
            <div class="metric-value">Employee</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Accessible Departments</div>
            <div class="metric-value">{len(user['departments'])}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Chat Questions</div>
            <div class="metric-value">{len([m for m in st.session_state.messages if m['role'] == 'user'])}</div>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("What can you do?")

    c1, c2 = st.columns(2)

    with c1:
        st.info(
            "💬 **AI Assistant**\n\n"
            "Ask questions about your company's documents."
        )

    with c2:
        st.info(
            "🔐 **Secure Access**\n\n"
            "Access is restricted according to your department."
        )

    st.write("### Available Departments")

    for department in user["departments"]:
        st.success(f"✓ {department}")


# ---------------- CHAT PAGE ----------------

def chat_page(user):

    st.markdown(
        "<div class='main-title'>AI Knowledge Assistant 💬</div>",
        unsafe_allow_html=True
    )

    st.caption(
        "Ask questions about company policies, documents and information."
    )

    st.divider()

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask something about company documents...")

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching company documents..."):

                answer, sources = ask(
                    question,
                    user["departments"]
                )

                response = answer

                if sources:
                    response += "\n\n**📚 Sources:**\n"
                    response += "\n".join(
                        f"- {source}" for source in sources
                    )

                st.markdown(response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })


# ---------------- ADMIN UPLOAD ----------------

def upload_page():

    st.markdown(
        "<div class='main-title'>Document Management 📁</div>",
        unsafe_allow_html=True
    )

    st.caption("Upload company PDF documents into the knowledge base.")

    st.info(
        "Only administrators can upload documents. "
        "Select the correct department before uploading."
    )

    department = st.selectbox(
        "Select Department",
        ["HR", "Finance", "IT"]
    )

    uploaded_file = st.file_uploader(
        "Upload PDF Document",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(f"Selected: {uploaded_file.name}")

        if st.button("Upload and Process Document"):

            temp_path = None

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as temp_file:

                    temp_file.write(uploaded_file.getvalue())
                    temp_path = temp_file.name

                with st.spinner("Reading PDF and generating embeddings..."):

                    chunks = ingest_file(
                        temp_path,
                        department
                    )

                if chunks > 0:
                    st.success(
                        f"Successfully processed {uploaded_file.name}! "
                        f"{chunks} text chunks added to {department}."
                    )
                else:
                    st.warning(
                        "No readable text found in this PDF."
                    )

            except Exception as error:

                st.error(f"Upload failed: {error}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)


# ---------------- MAIN APPLICATION ----------------

if st.session_state.user is None:

    login_page()

else:

    username = st.session_state.user
    user = USERS[username]

    with st.sidebar:

        st.markdown("# 🧠 Enterprise AI")

        st.caption("Knowledge Management System")

        st.divider()

        st.write(f"👤 **{username}**")
        st.write(f"🎯 {user['role']}")

        st.divider()

        st.markdown("### Navigation")

        if st.button("🏠 Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()

        if st.button("💬 AI Assistant", use_container_width=True):
            st.session_state.page = "Chat"
            st.rerun()

        if username == "admin":

            if st.button("📁 Document Upload", use_container_width=True):
                st.session_state.page = "Upload"
                st.rerun()

        st.divider()

        st.markdown("### Department Access")

        for department in user["departments"]:
            st.write(f"✓ {department}")

        st.divider()

        if st.button("🗑 Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        if st.button("Logout", use_container_width=True):

            st.session_state.user = None
            st.session_state.messages = []
            st.session_state.page = "Dashboard"

            st.rerun()

    if st.session_state.page == "Dashboard":
        dashboard(user)

    elif st.session_state.page == "Chat":
        chat_page(user)

    elif st.session_state.page == "Upload" and username == "admin":
        upload_page()

    else:
        dashboard(user)