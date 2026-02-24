# ============================================
# HOSPITAL RAG SYSTEM - Professional UI
# ============================================
from logger import log_chat, log_rebuild_event
from config import config
import streamlit as st
from src.utils import (
    check_documents_exist,
    check_vector_store_exists,
    rebuild_vector_store,
    format_answer_for_display,
    safe_ask_question
)
from src.vector_database import load_vector_store

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="City General Hospital — AI Assistant",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ============================================
# PROFESSIONAL CSS
# ============================================
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #f0f4f8;
    }

    /* Header */
    .hospital-header {
        background: linear-gradient(135deg, #1a3a5c, #2e86c1);
        padding: 25px 20px;
        border-radius: 12px;
        text-align: center;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .hospital-header h1 {
        font-size: 28px;
        margin: 0;
        font-weight: 700;
        letter-spacing: 1px;
    }
    .hospital-header p {
        font-size: 14px;
        margin: 5px 0 0 0;
        opacity: 0.85;
    }

    /* User message bubble */
    .user-bubble {
        background: #2e86c1;
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0 8px 60px;
        font-size: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }

    /* Bot message bubble */
    .bot-bubble {
        background: white;
        color: #1a3a5c;
        padding: 14px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 60px 8px 0;
        font-size: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 4px solid #27ae60;
    }

    /* Emergency bubble */
    .emergency-bubble {
        background: #fdedec;
        color: #922b21;
        padding: 14px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 60px 8px 0;
        font-size: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 4px solid #e74c3c;
    }

    /* Message labels */
    .msg-label {
        font-size: 11px;
        opacity: 0.6;
        margin-bottom: 3px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Input area */
    .stTextInput input {
        border-radius: 25px !important;
        border: 2px solid #2e86c1 !important;
        padding: 10px 20px !important;
        font-size: 15px !important;
    }

    /* Buttons */
    .stButton button {
        border-radius: 25px !important;
        font-weight: 600 !important;
    }

    /* Sidebar */
    .css-1d391kg {
        background-color: #1a3a5c !important;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ============================================
# SESSION STATE
# ============================================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "system_ready" not in st.session_state:
    st.session_state.system_ready = False


# ============================================
# INITIALIZE SYSTEM
# ============================================
def initialize_system():
    if not check_vector_store_exists():
        return False
    if st.session_state.vector_store is None:
        with st.spinner("⏳ Loading hospital knowledge base..."):
            st.session_state.vector_store = load_vector_store()
            st.session_state.system_ready = True
    return True


# ============================================
# SIDEBAR
# ============================================
with st.sidebar:
    st.markdown("## 🏥 City General Hospital")
    st.markdown("**AI Patient Assistant**")
    st.markdown("---")

    # System Status
    st.markdown("### 📊 System Status")
    docs_ok = check_documents_exist()
    vs_ok = check_vector_store_exists()

    st.markdown(f"{'✅' if docs_ok else '❌'} Documents")
    st.markdown(f"{'✅' if vs_ok else '❌'} Knowledge Base")

    st.markdown("---")

    # Admin Controls
    st.markdown("### 🔧 Quick Controls")
    if st.button("🔄 Rebuild Knowledge Base", use_container_width=True):
        with st.spinner("⏳ Rebuilding..."):
            vs = rebuild_vector_store()
            if vs:
                st.session_state.vector_store = vs
                st.session_state.system_ready = True
                st.success("✅ Done!")
            else:
                st.error("❌ Failed!")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("---")

    # Quick Questions
    st.markdown("### 💡 Quick Questions")
    quick_questions = [
        "Is there a cardiologist?",
        "Dr. Ahmed Rahman schedule?",
        "ECG test cost?",
        "Emergency number?",
        "Visiting hours?",
        "How to book appointment?"
    ]

    for q in quick_questions:
        if st.button(q, use_container_width=True, key=f"qq_{q}"):
            st.session_state.pending_question = q

    st.markdown("---")

    # Contact info in sidebar
    st.markdown("### 📞 Quick Contacts")
    st.markdown("🚨 Emergency: **01711-999000**")
    st.markdown("📅 Appointments: **01711-888000**")
    st.markdown("---")
    st.caption("City General Hospital © 2026")


# ============================================
# MAIN AREA
# ============================================

# Professional Header
st.markdown(f"""
<div class='hospital-header'>
    <h1>🏥 {config.HOSPITAL_NAME}</h1>
    <p>AI Patient Assistant — Available 24 hours, 7 days a week</p>
    <p style='font-size:12px; margin-top:5px;'>
        📍 {config.HOSPITAL_ADDRESS}
        &nbsp;|&nbsp;
        📞 {config.HOSPITAL_PHONE}
    </p>
</div>
""", unsafe_allow_html=True)

# System status banner
system_ready = initialize_system()

if not system_ready:
    st.warning("⚠️ Knowledge base not ready! Click **Rebuild Knowledge Base** in the sidebar.")
else:
    st.success("✅ AI Assistant is online and ready to help you!")

# ============================================
# WELCOME MESSAGE (shown when no chat yet)
# ============================================
if not st.session_state.chat_history:
    st.markdown("""
    <div class='bot-bubble'>
        <div class='msg-label'>🏥 Hospital AI</div>
        Hello! Welcome to City General Hospital. 😊<br><br>
        I can help you with:<br>
        • 👨‍⚕️ Doctor information & schedules<br>
        • 📅 Appointment booking guidance<br>
        • 🧪 Test & service pricing<br>
        • 🏨 Hospital facilities & timings<br>
        • 📞 Contact information<br><br>
        How can I assist you today?
    </div>
    """, unsafe_allow_html=True)

# ============================================
# CHAT HISTORY DISPLAY
# ============================================
for chat in st.session_state.chat_history:
    # User message
    st.markdown(f"""
    <div style='text-align:right'>
        <div class='msg-label'>👤 You</div>
        <div class='user-bubble'>{chat['question']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Bot message
    is_emergency = chat.get("is_emergency", False)
    bubble_class = "emergency-bubble" if is_emergency else "bot-bubble"
    label = "🚨 Emergency Alert" if is_emergency else "🏥 Hospital AI"

    st.markdown(f"""
    <div class='msg-label'>{label}</div>
    <div class='{bubble_class}'>{chat['answer'].replace(chr(10), '<br>')}</div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ============================================
# QUESTION INPUT
# ============================================
st.markdown("### 💬 Ask Your Question")

# Handle quick question clicks
default_q = ""
if "pending_question" in st.session_state:
    default_q = st.session_state.pending_question
    del st.session_state.pending_question

user_question = st.text_input(
    label="Your question:",
    placeholder="e.g. Is there a cardiologist? What is the appointment schedule?",
    value=default_q,
    label_visibility="collapsed"
)

col1, col2 = st.columns([4, 1])
with col1:
    ask_btn = st.button("🔍 Ask Question", use_container_width=True, type="primary")
with col2:
    clear_btn = st.button("🗑️ Clear", use_container_width=True)

if clear_btn:
    st.rerun()

# ============================================
# PROCESS & ANSWER
# ============================================
if ask_btn and user_question.strip():
    if not system_ready:
        st.error("❌ Please rebuild the knowledge base first!")
    else:
        with st.spinner("🤖 Searching hospital records..."):
            result = safe_ask_question(
                user_question,
                st.session_state.vector_store,
                st.session_state.chat_history
            )

            # Log the conversation
            log_chat(user_question, result)

            st.session_state.chat_history.append({
            "question": user_question,
            "answer": result["answer"],
            "is_emergency": result.get("is_emergency", False)
            })
            

        st.rerun()

elif ask_btn and not user_question.strip():
    st.warning("⚠️ Please type a question first!") 

# ============================================
# FOOTER
# ============================================
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#666; font-size:13px;'>
    🏥 <b>City General Hospital AI Assistant</b><br>
    This assistant provides general hospital information only.<br>
    🚨 For medical emergencies, call <b>01711-999000</b> immediately.
</div>
""", unsafe_allow_html=True)