# ============================================
# HOSPITAL RAG SYSTEM - Logging System
# ============================================
# Tracks all patient questions, answers, and
# system events for hospital management review.

import os
import json
import csv
from datetime import datetime
from pathlib import Path

# Log files location
LOGS_FOLDER = Path("logs")
CHAT_LOG_FILE = LOGS_FOLDER / "chat_history.csv"
ERROR_LOG_FILE = LOGS_FOLDER / "error_log.txt"
STATS_LOG_FILE = LOGS_FOLDER / "daily_stats.json"


def setup_logs_folder():
    """Creates the logs folder if it doesn't exist."""
    LOGS_FOLDER.mkdir(exist_ok=True)

    # Create CSV with headers if it doesn't exist
    if not CHAT_LOG_FILE.exists():
        with open(CHAT_LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp",
                "question",
                "answer_preview",
                "was_emergency",
                "was_sensitive",
                "sources",
                "response_type"
            ])


def log_chat(question: str, result: dict):
    """
    Logs every patient question and answer to CSV.
    Hospital management can open this in Excel!
    """
    setup_logs_folder()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    answer_preview = result.get("answer", "")[:100] + "..."
    was_emergency = result.get("is_emergency", False)
    was_sensitive = result.get("is_sensitive", False)
    sources = ", ".join(result.get("sources", []))

    # Determine response type
    if was_emergency:
        response_type = "EMERGENCY"
    elif was_sensitive:
        response_type = "SENSITIVE"
    elif result.get("error"):
        response_type = "ERROR"
    else:
        response_type = "NORMAL"

    try:
        with open(CHAT_LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                question,
                answer_preview,
                was_emergency,
                was_sensitive,
                sources,
                response_type
            ])
    except Exception as e:
        log_error(f"Failed to log chat: {e}")


def log_error(error_message: str):
    """Logs system errors to a text file."""
    setup_logs_folder()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {error_message}\n")


def log_rebuild_event():
    """Logs when the knowledge base is rebuilt."""
    setup_logs_folder()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] ✅ Knowledge base rebuilt by admin\n")


def get_chat_stats() -> dict:
    """
    Reads the chat log and returns useful statistics
    for hospital management.
    """
    setup_logs_folder()

    if not CHAT_LOG_FILE.exists():
        return {
            "total_questions": 0,
            "emergency_count": 0,
            "sensitive_count": 0,
            "normal_count": 0,
            "top_questions": []
        }

    total = 0
    emergency = 0
    sensitive = 0
    normal = 0
    questions = []

    try:
        with open(CHAT_LOG_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total += 1
                questions.append(row.get("question", ""))

                rtype = row.get("response_type", "NORMAL")
                if rtype == "EMERGENCY":
                    emergency += 1
                elif rtype == "SENSITIVE":
                    sensitive += 1
                else:
                    normal += 1

    except Exception as e:
        log_error(f"Failed to read stats: {e}")

    return {
        "total_questions": total,
        "emergency_count": emergency,
        "sensitive_count": sensitive,
        "normal_count": normal,
        "recent_questions": questions[-5:] if questions else []
    }


def print_stats():
    """Prints a beautiful stats report."""
    stats = get_chat_stats()

    print("\n" + "="*50)
    print("📊 HOSPITAL RAG SYSTEM — USAGE STATISTICS")
    print("="*50)
    print(f"💬 Total Questions    : {stats['total_questions']}")
    print(f"✅ Normal Questions   : {stats['normal_count']}")
    print(f"🚨 Emergency Alerts   : {stats['emergency_count']}")
    print(f"🛡️  Sensitive Blocked  : {stats['sensitive_count']}")
    print("-"*50)

    if stats["recent_questions"]:
        print("🕐 Recent Questions:")
        for q in stats["recent_questions"]:
            print(f"   • {q[:60]}")

    print("="*50)


if __name__ == "__main__":
    print_stats()