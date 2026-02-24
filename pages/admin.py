# ============================================
# HOSPITAL RAG SYSTEM - Admin Panel
# ============================================
# This page is for hospital management only!
# They can upload documents and rebuild the AI.
from logger import log_rebuild_event, get_chat_stats, print_stats
import streamlit as st
import os
import shutil
from pathlib import Path
from src.utils import (
    get_system_status,
    print_system_status,
    rebuild_vector_store,
    get_all_document_files,
    delete_vector_store
)

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="Admin Panel — Hospital RAG",
    page_icon="⚙️",
    layout="wide"
)

# ============================================
# SIMPLE ADMIN PASSWORD PROTECTION
# ============================================
ADMIN_PASSWORD = "hospital2026"

def check_password():
    """Simple password protection for admin panel."""
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

    if st.session_state.admin_logged_in:
        return True

    st.markdown("## 🔐 Admin Login")
    st.markdown("This page is for hospital staff only.")

    password = st.text_input("Enter Admin Password:", type="password")
    if st.button("Login"):
        if password == ADMIN_PASSWORD:
            st.session_state.admin_logged_in = True
            st.rerun()
        else:
            st.error("❌ Wrong password! Please try again.")
    return False


# ============================================
# MAIN ADMIN PANEL
# ============================================
if not check_password():
    st.stop()

st.title("⚙️ Hospital RAG — Admin Panel")
st.markdown("Welcome, Hospital Staff! Manage your AI knowledge base here.")
st.markdown("---")

# ============================================
# SYSTEM STATUS SECTION
# ============================================
st.subheader("📊 System Status")

status = get_system_status()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="📄 Total Documents",
        value=status["documents_found"]
    )

with col2:
    vs_status = "✅ Ready" if status["vector_store_ready"] else "❌ Not Built"
    st.metric(
        label="🗄️ Knowledge Base",
        value=vs_status
    )

with col3:
    st.metric(
        label="🕐 Last Checked",
        value=status["last_checked"].split(" ")[1]  # show only time
    )

st.markdown("---")

# ============================================
# DOCUMENT LIST SECTION
# ============================================
st.subheader("📁 Current Documents in System")

doc_files = get_all_document_files()

if doc_files:
    for f in doc_files:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"📄 `{f}`")
        with col2:
            if st.button("🗑️ Delete", key=f"del_{f}"):
                os.remove(f)
                st.success(f"Deleted {f}")
                st.rerun()
else:
    st.warning("⚠️ No documents found! Please upload some below.")

st.markdown("---")

# ============================================
# UPLOAD NEW DOCUMENTS SECTION
# ============================================
st.subheader("📤 Upload New Hospital Documents")
st.markdown("Upload `.txt`, `.pdf`, or `.docx` files with hospital information.")

# Choose which folder to upload to
upload_category = st.selectbox(
    "Select Document Category:",
    ["doctors", "services", "general"]
)

uploaded_files = st.file_uploader(
    "Choose files to upload:",
    type=["txt", "pdf", "docx"],
    accept_multiple_files=True
)

if st.button("📤 Upload Documents", use_container_width=True):
    if uploaded_files:
        upload_path = Path("documents") / upload_category
        upload_path.mkdir(parents=True, exist_ok=True)

        for uploaded_file in uploaded_files:
            file_path = upload_path / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"✅ Uploaded: {uploaded_file.name}")

        st.info("📌 Don't forget to rebuild the knowledge base below!")
    else:
        st.warning("⚠️ Please select files to upload first!")

st.markdown("---")

# ============================================
# REBUILD KNOWLEDGE BASE SECTION
# ============================================
st.subheader("🔄 Rebuild AI Knowledge Base")
st.markdown("""
After uploading new documents or making changes,
you **must rebuild** the knowledge base so the AI learns the new information.
""")

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Rebuild Knowledge Base", use_container_width=True, type="primary"):
        with st.spinner("⏳ Rebuilding knowledge base... please wait..."):
            vector_store = rebuild_vector_store()
            if vector_store:
                st.success("✅ Knowledge base rebuilt successfully!")
                log_rebuild_event()
                st.balloons()
            else:
                st.error("❌ Rebuild failed! Check your documents folder.")

with col2:
    if st.button("🗑️ Delete Knowledge Base", use_container_width=True):
        delete_vector_store()
        st.warning("⚠️ Knowledge base deleted! Please rebuild.")
        st.rerun()

st.markdown("---")

# ============================================
# HOSPITAL INFO SECTION
# ============================================
st.subheader("ℹ️ Quick Tips for Management")

st.info("""
**How to update hospital information:**

1. 📝 Edit or create `.txt` files in the `documents/` folder
2. 📤 Or upload new files using the uploader above
3. 🔄 Click **Rebuild Knowledge Base** after any changes
4. ✅ The AI will immediately learn the new information!

**Document categories:**
- `doctors/` → Doctor profiles, schedules, fees
- `services/` → Tests, procedures, pricing
- `general/` → Hospital info, contacts, policies
""")

st.markdown("---")
# ============================================
# USAGE STATISTICS SECTION
# ============================================
st.subheader("📊 Patient Question Statistics")

stats = get_chat_stats()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💬 Total Questions", stats["total_questions"])
with col2:
    st.metric("✅ Normal", stats["normal_count"])
with col3:
    st.metric("🚨 Emergencies", stats["emergency_count"])
with col4:
    st.metric("🛡️ Blocked", stats["sensitive_count"])

if stats["recent_questions"]:
    st.markdown("**🕐 Recent Patient Questions:**")
    for q in stats["recent_questions"]:
        st.markdown(f"• {q}")

st.markdown("---")

# Logout button
if st.button("🚪 Logout"):
    st.session_state.admin_logged_in = False
    st.rerun()

st.caption("⚙️ Hospital RAG Admin Panel — City General Hospital © 2026")