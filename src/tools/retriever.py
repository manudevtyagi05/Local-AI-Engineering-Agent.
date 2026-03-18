"""ChromaDB search wrapper"""

from langchain_core.tools import tool
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# 1. Initialize the embedding model
# CRITICAL: This must exactly match the model used in db_builder.py
embeddings = OllamaEmbeddings(
    model="nomic-embed-text", base_url="http://localhost:11434"
)

# 2. Connect to the existing local database
vector_store = Chroma(
    persist_directory="./db",
    embedding_function=embeddings,
    collection_name="ai_engineer_codebase",
)

# Configure it to return the top 5 closest matching chunks
vector_retriever = vector_store.as_retriever(search_kwargs={"k": 5})


# 3. Wrap the function as a LangChain tool
@tool
def search_codebase(query: str) -> str:
    """
    Searches the local codebase for the given query and returns relevant code snippets.
    Use this tool when you need to find specific functions, classes, implementations,
    or architectural logic in the user's project.
    """
    # Fetch the relevant Document objects from ChromaDB
    docs = vector_retriever.invoke(query)

    if not docs:
        return "No relevant code context found in the database."

    # Format the results so the LLM knows exactly which file the code came from
    formatted_context = ""
    for i, doc in enumerate(docs):
        # Extract the file path from the metadata we saved during ingestion
        source_file = doc.metadata.get("source", "Unknown File")

        formatted_context += f"\n--- Snippet {i+1} | Source: {source_file} ---\n"
        formatted_context += f"{doc.page_content}\n"

    return formatted_context


# ---------------------------------------------------------------------------
# Quick Test Block
# ---------------------------------------------------------------------------
def test_retriever():
    """Tests the retriever tool with a mock question."""
    test_question = "What is the logic for each step?"
    print(f"🔍 Searching database for: '{test_question}'...\n")

    # Because it is wrapped in @tool, we use .invoke() to call it
    results = search_codebase.invoke(test_question)

    print("🎯 Retrieval Results:\n")
    print(results)


if __name__ == "__main__":
    test_retriever()
