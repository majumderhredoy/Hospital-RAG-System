# ============================================
# HOSPITAL RAG SYSTEM - Text Splitter
# ============================================
# This file takes large documents and cuts them
# into smaller chunks the AI can search efficiently.

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def split_documents(documents: list[Document]) -> list[Document]:
    """
    Takes a list of loaded documents and splits them
    into smaller, overlapping chunks.

    chunk_size = 1000  → Each chunk is ~1000 characters long
    chunk_overlap = 200 → Chunks overlap by 200 characters
                          (so we don't lose info at the edges)
    """

    print("✂️  Splitting documents into chunks...")
    print("=" * 50)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    print(f"📄 Original documents : {len(documents)}")
    print(f"🔪 Total chunks created: {len(chunks)}")
    print("=" * 50)
    print("✅ Splitting complete!\n")

    return chunks


def preview_chunks(chunks: list[Document], num_preview: int = 3):
    """
    Shows a preview of the first few chunks.
    Useful for debugging and understanding the data.
    """
    print(f"\n👀 Preview of first {num_preview} chunks:")
    print("=" * 50)

    for i, chunk in enumerate(chunks[:num_preview]):
        print(f"\n--- CHUNK {i + 1} ---")
        print(f"Length : {len(chunk.page_content)} characters")
        print(f"Source : {chunk.metadata.get('source', 'Unknown')}")
        print(f"Content:\n{chunk.page_content[:300]}...")
        print("-" * 40)


def test_text_splitter():
    """
    Test function — loads documents and splits them,
    then shows a preview of the chunks.
    """
    # Import here to avoid circular imports
    from src.document_loader import load_all_documents

    print("🧪 TESTING TEXT SPLITTER")
    print("=" * 50)

    # Step 1: Load documents
    documents = load_all_documents()

    if not documents:
        print("❌ No documents found! Run Step 5 first.")
        return

    # Step 2: Split them
    chunks = split_documents(documents)

    # Step 3: Preview the chunks
    preview_chunks(chunks)

    print(f"\n✅ Text splitting test complete!")
    print(f"📊 Summary: {len(documents)} documents → {len(chunks)} chunks")


if __name__ == "__main__":
    test_text_splitter()