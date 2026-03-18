"""Refactoring & Code Smell Detector"""

import os
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage


def suggest_refactor(target_file_path: str) -> str:
    """
    Reads a file, analyzes it for code smells, and returns a refactored version.
    """
    print(f"🛠️ Analyzing '{target_file_path}' for code smells...")

    if not os.path.exists(target_file_path):
        return f"Error: The file '{target_file_path}' does not exist."

    try:
        with open(target_file_path, "r", encoding="utf-8") as file:
            file_content = file.read()
    except Exception as e:  # pylint: disable=broad-exception-caught
        return f"Error reading file: {e}"

    # Initialize local LLM
    llm = ChatOllama(
        model="deepseek-coder:1.3b",
        base_url="http://localhost:11434",
        temperature=0.2,  # Keep it low for precise code generation
        num_ctx=2048,
    )

    # Define the Staff Engineer / Clean Code persona
    system_prompt = """You are an expert Staff Software Engineer known for writing clean, 
    maintainable, and highly efficient code.
    
    Your task is to analyze the provided source code and suggest refactoring improvements.
    
    Requirements:
    1. CRITIQUE: Briefly list any "Code Smells" you find (e.g., deep nesting, functions 
       that are too long, poor variable naming, lack of error handling, SOLID violations).
    2. REFACTOR: Provide the fully refactored, cleaner version of the code.
    3. EXPLAIN: Briefly explain why your refactored version is better.
    """

    print("🤖 DeepSeek is reviewing and refactoring your code...")
    response = llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Here is the code to review:\n\n{file_content}"),
        ]
    )

    # We do not need aggressive markdown stripping here because we actually WANT
    # the LLM to format its response with headers and code blocks.
    return response.content.strip()


# --- Quick Local Test ---
if __name__ == "__main__":
    SAMPLE_FILE = "src/tools/retriever.py"
    print(suggest_refactor(SAMPLE_FILE))
