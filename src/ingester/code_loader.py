"""Filesystem scanner + LanguageParser"""

import os
from typing import List
from langchain_core.documents import Document
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers import LanguageParser


def ingest_codebase(
    target_path: str, allowed_extensions: List[str] = None
) -> List[Document]:
    """
    Scans a target directory, filters for specific code files, and parses
    them into LangChain Document objects using AST-aware syntax parsing.

    Args:
        target_path (str): The root directory of the codebase to ingest.
        allowed_extensions (List[str], optional): Extensions to include.
            Defaults to [".py", ".js", ".ts", ".jsx", ".tsx"].

    Returns:
        List[Document]: A list of parsed code snippets with metadata attached.
    """

    # 1. Set default extensions if none are provided
    if allowed_extensions is None:
        allowed_extensions = [".py", ".js", ".ts", ".jsx", ".tsx"]

    # 2. Validate that the provided path actually exists and is a directory
    if not os.path.exists(target_path):
        raise FileNotFoundError(f"Error: The path '{target_path}' does not exist.")
    if not os.path.isdir(target_path):
        raise NotADirectoryError(
            f"Error: The path '{target_path}' must be a directory."
        )

    print(f"Scanning '{target_path}' for files ending in: {allowed_extensions}...")

    # 3. Initialize the GenericLoader
    # The GenericLoader acts as our directory crawler.
    # - path: Where to start looking
    # - glob: "**/*" means search recursively through all subdirectories
    # - suffixes: Only grab files matching our allowed_extensions list
    # - parser: LanguageParser reads the code's Abstract Syntax Tree (AST) to
    #           extract classes and functions cleanly, rather than blindly cutting text.
    loader = GenericLoader.from_filesystem(
        path=target_path,
        glob="**/*",
        suffixes=allowed_extensions,
        parser=LanguageParser(),
    )

    # 4. Load the documents into memory
    # This executes the scan and parse operation.
    # 'raw_documents' is now a list of LangChain Document objects.
    try:
        raw_documents = loader.load()
        print(f"Successfully ingested {len(raw_documents)} code chunks.")
        return raw_documents
    except OSError as e:
        # Catches file system errors (e.g., PermissionError, FileNotFoundError)
        print(f"Filesystem error while reading the codebase: {e}")
        return []
    except UnicodeDecodeError as e:
        # Catches errors if a file has weird encoding that the parser can't read
        print(f"Encoding error encountered during parsing: {e}")
        return []


# ---------------------------------------------------------------------------
# Quick Test Block
# If you run this specific file directly from the terminal (python src/ingester/code_loader.py),
# it will test itself on the current directory.
# ---------------------------------------------------------------------------
def test_ingester():
    """Runs a quick local test of the ingest_codebase function."""
    test_path = "./src"
    docs = ingest_codebase(test_path)

    if docs:
        print("\n--- Sample Output ---")
        print(f"Total Documents Found: {len(docs)}")
        print(f"Metadata of Doc 1: {docs[0].metadata}")
        print(f"Content Snippet: {docs[0].page_content[:100]}...\n")


if __name__ == "__main__":
    test_ingester()
