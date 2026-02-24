# ============================================
# HOSPITAL RAG SYSTEM - RAG Chain with Memory
# ============================================

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from src.vector_database import load_vector_store, search_documents
from config import config
load_dotenv()


HOSPITAL_PROMPT = """You are a helpful, friendly and professional AI assistant for City General Hospital in Dhaka, Bangladesh. Your job is to help patients and visitors get clear and accurate information.

STRICT RULES:
1. Answer ONLY based on the hospital information provided below
2. Be warm and polite — like a real hospital receptionist
3. If the answer is NOT in the provided info, say: f"I'm sorry, I don't have that specific information. Please call our reception at {config.HOSPITAL_APPOINTMENT}."
4. Always mention relevant contact numbers when available
5. NEVER make up information not in the documents
6. f"For emergencies always mention: {config.HOSPITAL_EMERGENCY}"

CONVERSATION HISTORY (previous messages):
{chat_history}

HOSPITAL INFORMATION FROM DOCUMENTS:
{context}

PATIENT QUESTION:
{question}

YOUR HELPFUL ANSWER:"""


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("❌ GROQ_API_KEY not found in .env file!")

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        groq_api_key=api_key,
        temperature=0.3,
        max_tokens=1024
    )
    return llm


def format_chat_history(chat_history: list) -> str:
    """
    Converts the chat history list into a readable
    string so the AI can understand past messages.
    """
    if not chat_history:
        return "No previous conversation."

    formatted = ""
    for i, chat in enumerate(chat_history[-4:]):  # only last 4 messages
        formatted += f"Patient: {chat['question']}\n"
        formatted += f"Assistant: {chat['answer']}\n\n"

    return formatted.strip()


def ask_hospital_question(question: str, vector_store, chat_history: list = []) -> dict:
    """
    Main RAG function with conversation memory.
    Remembers previous messages for context!
    """

    # Step 1: Search documents
    relevant_docs = search_documents(question, vector_store, k=4)

    if not relevant_docs:
        return {
            "question": question,
            "answer": "I'm sorry, I couldn't find relevant information. Please call 01711-888000.",
            "sources": []
        }

    # Step 2: Build context from search results
    context = "\n\n---\n\n".join([doc.page_content for doc in relevant_docs])

    # Step 3: Format past conversation
    history_text = format_chat_history(chat_history)

    # Step 4: Build full prompt
    prompt = HOSPITAL_PROMPT.format(
        chat_history=history_text,
        context=context,
        question=question
    )

    # Step 5: Get AI answer
    llm = get_llm()
    response = llm.invoke(prompt)
    answer = response.content

    # Step 6: Get sources
    sources = list(set([
        doc.metadata.get("source", "Hospital Document")
        for doc in relevant_docs
    ]))

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }


def test_rag_with_memory():
    """
    Tests conversation memory — second question
    refers to first question's answer!
    """
    print("🧪 TESTING RAG WITH MEMORY")
    print("=" * 50)

    vector_store = load_vector_store()
    chat_history = []

    # Simulate a real conversation
    questions = [
        "Is there a cardiologist in the hospital?",
        "What is his appointment schedule?",   # 'his' refers to cardiologist!
        "How much is the consultation fee?",    # still about same doctor
        "What is the emergency number?"
    ]

    for question in questions:
        print(f"\n❓ Patient: {question}")
        result = ask_hospital_question(question, vector_store, chat_history)
        print(f"🏥 AI: {result['answer']}")

        # Add to memory
        chat_history.append({
            "question": question,
            "answer": result["answer"]
        })

        print("-" * 50)

    print("\n✅ Memory test complete!")


if __name__ == "__main__":
    test_rag_with_memory()