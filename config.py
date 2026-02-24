# ============================================
# HOSPITAL RAG SYSTEM - Central Configuration
# ============================================
# Change hospital details HERE and it updates
# everywhere in the system automatically!

import os
from dotenv import load_dotenv

load_dotenv()


class HospitalConfig:
    """
    Central configuration for the hospital RAG system.
    All settings in one place — easy to update!
    """

    # ---- Hospital Identity ----
    HOSPITAL_NAME = os.getenv("HOSPITAL_NAME", "City General Hospital")
    HOSPITAL_PHONE = os.getenv("HOSPITAL_PHONE", "+880-2-111-222-333")
    HOSPITAL_EMAIL = os.getenv("HOSPITAL_EMAIL", "info@citygeneralhospital.com")
    HOSPITAL_ADDRESS = os.getenv("HOSPITAL_ADDRESS", "123 Medical Street, Dhaka")
    HOSPITAL_EMERGENCY = os.getenv("HOSPITAL_EMERGENCY", "01711-999000")
    HOSPITAL_APPOINTMENT = os.getenv("HOSPITAL_APPOINTMENT", "01711-888000")

    # ---- AI Settings ----
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = "llama-3.1-8b-instant"
    AI_TEMPERATURE = 0.3
    AI_MAX_TOKENS = 1024

    # ---- Embedding Settings ----
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DEVICE = "cpu"

    # ---- RAG Settings ----
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K_RESULTS = 4

    # ---- Paths ----
    DOCUMENTS_PATH = "documents"
    VECTOR_STORE_PATH = "vector_store"

    # ---- Admin Settings ----
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "hospital2026")

    # ---- App Settings ----
    APP_TITLE = f"{HOSPITAL_NAME} — AI Assistant"
    APP_ICON = "🏥"

    @classmethod
    def validate(cls):
        """
        Checks that all required settings are present.
        Call this on startup to catch problems early!
        """
        errors = []

        if not cls.GROQ_API_KEY:
            errors.append("❌ GROQ_API_KEY missing from .env file!")

        if not cls.HOSPITAL_NAME:
            errors.append("❌ HOSPITAL_NAME missing from .env file!")

        if errors:
            print("\n⚠️  CONFIGURATION ERRORS:")
            for error in errors:
                print(f"  {error}")
            return False

        print("✅ Configuration valid!")
        return True

    @classmethod
    def print_config(cls):
        """Prints current configuration (hides secret keys)."""
        print("\n" + "="*50)
        print("⚙️  HOSPITAL RAG SYSTEM — CONFIGURATION")
        print("="*50)
        print(f"🏥 Hospital Name  : {cls.HOSPITAL_NAME}")
        print(f"📞 Phone          : {cls.HOSPITAL_PHONE}")
        print(f"📧 Email          : {cls.HOSPITAL_EMAIL}")
        print(f"📍 Address        : {cls.HOSPITAL_ADDRESS}")
        print(f"🚨 Emergency      : {cls.HOSPITAL_EMERGENCY}")
        print(f"📅 Appointments   : {cls.HOSPITAL_APPOINTMENT}")
        print("-"*50)
        print(f"🤖 AI Model       : {cls.GROQ_MODEL}")
        print(f"🔢 Chunk Size     : {cls.CHUNK_SIZE}")
        print(f"🔍 Top K Results  : {cls.TOP_K_RESULTS}")
        print(f"🔑 Groq Key       : {'✅ Set' if cls.GROQ_API_KEY else '❌ Missing'}")
        print("="*50)


# Single instance to import everywhere
config = HospitalConfig()


if __name__ == "__main__":
    config.print_config()
    config.validate()