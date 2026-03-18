"""The API Docs & PRD Generator"""

import os
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage


def generate_documentation(target_file_path: str) -> str:
    """
    Reads a source code file and generates structured Markdown documentation.
    """
    print(f"📄 Analyzing '{target_file_path}' for documentation...")

    # 1. Validate and read the target file
    if not os.path.exists(target_file_path):
        return f"Error: The file '{target_file_path}' does not exist."

    try:
        with open(target_file_path, "r", encoding="utf-8") as file:
            file_content = file.read()
    except Exception as e:  # pylint: disable=broad-exception-caught
        return f"Error reading file: {e}"

    # 2. Initialize the local LLM
    # We use num_ctx=2048 again to prevent the "exit status 2" memory crash!
    llm = ChatOllama(
        model="deepseek-coder:1.3b",
        base_url="http://localhost:11434",
        temperature=0.2,  # Slightly higher than testing for better natural language
        num_ctx=2048,
    )

    # 3. Define the Technical Writer persona
    system_prompt = """You are an expert Senior Technical Writer and Staff Engineer.
    Your task is to analyze the provided source code and generate beautiful, 
    highly structured Markdown documentation for it.
    
    Requirements:
    1. Title: Start with a # Header naming the file or module.
    2. Overview: Provide a brief summary of what this code does.
    3. Architecture/Logic: Explain how the main components interact.
    4. Functions/Classes: List every major function/class with:
       - A brief description.
       - Arguments (with expected types).
       - Return values.
    5. OUTPUT ONLY VALID MARKDOWN. Do not include conversational filler like "Here is your documentation."
    """

    # 4. Invoke the model
    print("🤖 DeepSeek is writing your documentation...")
    response = llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Here is the code to document:\n\n{file_content}"),
        ]
    )

    # 5. Aggressive Markdown Cleaning
    raw_output = response.content

    # Rips out all markdown code block tags the LLM might have scattered around
    clean_text = raw_output.replace("```markdown", "").replace("```", "")

    # The LLM almost always starts the actual document with a Header (#)
    # This chops off the conversational intro ("Here is your code...")
    if "#" in clean_text:
        clean_text = clean_text[clean_text.find("#") :]

    return clean_text.strip()


# --- Quick Local Test ---
if __name__ == "__main__":
    SAMPLE_FILE = "src/agent/state.py"
    print(generate_documentation(SAMPLE_FILE))
