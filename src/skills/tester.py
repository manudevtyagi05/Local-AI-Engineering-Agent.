"""Generative Modules"""

import os
import re
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage


def generate_test_skeleton(target_file_path: str) -> str:
    """
    Reads a file, detects its language, and generates a test skeleton
    (Pytest for Python, Jest for JS/TS).
    """
    print(f"🧪 Analyzing '{target_file_path}' for test generation...")

    if not os.path.exists(target_file_path):
        return f"Error: The file '{target_file_path}' does not exist."

    try:
        with open(target_file_path, "r", encoding="utf-8") as file:
            file_content = file.read()
    except Exception as e:  # pylint: disable=broad-exception-caught
        return f"Error reading file: {e}"

    # 1. Detect the language and framework dynamically
    ext = os.path.splitext(target_file_path)[1].lower()
    if ext in [".js", ".jsx", ".ts", ".tsx"]:
        language = "JavaScript/TypeScript"
        framework = "Jest"
    else:
        # Default to Python
        language = "Python"
        framework = "pytest"

    # 2. Initialize the local LLM
    llm = ChatOllama(
        model="deepseek-coder:1.3b",
        base_url="http://localhost:11434",
        temperature=0.1,
        num_ctx=2048,
    )

    # 3. Dynamic System Prompt
    system_prompt = f"""You are an expert Senior SDET.
    Your task is to analyze the provided {language} code and generate a comprehensive 
    {framework} test suite skeleton.
    
    Requirements:
    1. Use the '{framework}' framework.
    2. Write test stubs for every function and class method found in the code.
    3. Include tests for standard execution paths (happy path).
    4. Include tests for edge cases and error handling.
    5. Use clear, descriptive test names.
    6. Include comments inside the test stubs explaining what needs to be mocked.
    7. OUTPUT ONLY VALID {language.upper()} CODE. Do not include conversational text.
    """

    print(f"🤖 DeepSeek is writing your {framework} tests...")
    response = llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Here is the code to test:\n\n{file_content}"),
        ]
    )

    # 4. Universal Markdown Extraction (Regex)
    raw_output = response.content

    # This regex looks for ``` followed by ANY optional letters (python, js, typescript),
    # a newline, and captures everything until the closing ```.
    # re.DOTALL allows the dot (.) to match newlines as well.
    match = re.search(r"```[a-zA-Z]*\n(.*?)```", raw_output, re.DOTALL)

    if match:
        return match.group(1).strip()  # Return just the clean code

    # Fallback if the LLM actually followed the prompt and didn't use markdown tags
    return raw_output.strip()


if __name__ == "__main__":
    SAMPLE_FILE = "src/agent/state.py"
    print(generate_test_skeleton(SAMPLE_FILE))
