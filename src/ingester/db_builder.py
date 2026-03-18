"""Vectorization & Storage"""

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Import the ingester we built in Step 2
from src.ingester.code_loader import ingest_codebase


def build_vector_database(
    source_path: str,
    persist_dir: str = "./db",
    collection_name: str = "ai_engineer_codebase",
) -> Chroma:
    """
    Ingests code from a directory, chunks it, generates embeddings,
    and stores them persistently in a local ChromaDB instance.
    """

    # 1. Load the raw documents using our AST parser
    print(f"Loading codebase from '{source_path}'...")
    raw_documents = ingest_codebase(source_path)

    if not raw_documents:
        print("No documents found to embed. Exiting.")
        return None

    # Optional but Recommended: Secondary Chunking
    # Even though LanguageParser extracts functions/classes, some might still be
    # too large for the embedding model's context window. We split them safely.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,  # Overlap prevents cutting concepts in half
    )

    print("Chunking documents into optimal sizes for embedding...")
    chunked_docs = text_splitter.split_documents(raw_documents)
    print(
        f"Generated {len(chunked_docs)} chunks from {len(raw_documents)} original files."
    )

    # 2. Initialize the Local Embedding Model
    # nomic-embed-text is highly efficient for local RAG pipelines.
    print("Initializing Ollama Embeddings (nomic-embed-text)...")
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text",
        # Make sure Ollama is running locally on this port
        base_url="http://localhost:11434",
    )

    # 3. Create and Persist the Vector Store
    print(f"Generating vectors and saving to '{persist_dir}'...")
    print("⏳ This might take a few minutes depending on your hardware...")

    # Chroma.from_documents handles the heavy lifting:
    # It batches the docs, calls Ollama to embed them, and saves them to the db/ folder.
    vector_store = Chroma.from_documents(
        documents=chunked_docs,
        embedding=embeddings,
        persist_directory=persist_dir,
        collection_name=collection_name,
    )

    print("✅ Vector database successfully built and stored!")
    return vector_store


if __name__ == "__main__":
    # IMPORTANT: Point this at your source code directory (e.g., "./src"),
    # NOT the root ".", to avoid embedding your entire .venv or node_modules folder.
    TARGET_DIR = "./src"

    # Build the database
    build_vector_database(source_path=TARGET_DIR, persist_dir="./db")
