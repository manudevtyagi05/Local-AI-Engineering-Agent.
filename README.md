# 🤖 Local AI Engineering Agent

A fully local, privacy-first AI Staff Engineer that lives in your terminal and your IDE.

This agent uses **LangGraph** for autonomous reasoning, **ChromaDB** for RAG (Retrieval-Augmented Generation) codebase memory, and **Ollama** to run lightweight, powerful models entirely on your own hardware.

---

## ✨ Features

- **🧠 Context-Aware Chat:** Ask questions about your architecture, and the agent will read your local files to answer.
- **🧪 Auto-Tester:** Generates Pytest/Jest skeletons for any file.
- **📚 Auto-Documenter:** Writes beautiful Markdown documentation for your modules.
- **🛠️ Code Refactorer:** Analyzes files for code smells and suggests clean-code refactoring.
- **💻 Resident Shell:** A persistent, interactive REPL terminal loop.
- **🔌 IDE Integration:** Acts as a drop-in OpenAI-compatible backend for VS Code/Cursor.

---

## 📋 Prerequisites

1. **Python 3.11+**
2. **uv**: The blazing-fast Python package manager (`pip install uv`).
3. **Ollama**: Installed and running locally on `localhost:11434`.

---

## 🚀 Installation & Setup

### 1. Clone & Install Dependencies

```bash
uv sync
2. Download the Local LLMs
Bash
# The "Brain" (Reasoning & Orchestration)
ollama pull qwen2.5-coder:1.5b

# The "Skills" (Testing, Documenting, Refactoring)
ollama pull deepseek-coder:1.3b

# The "Memory" (Embeddings)
ollama pull nomic-embed-text
3. Configure the Environment
Create a .env file in the root directory:

Code snippet
OLLAMA_MODEL=deepseek-coder:1.3b
OLLAMA_BASE_URL=http://localhost:11434
CHROMA_PATH=./db
SOURCE_CODE_PATH=./src
🎮 Usage 1: The Resident Agent Shell (Terminal)
Start the agent:

Bash
uv run python main.py start
Available Commands:
| Command | Description |
| :--- | :--- |
| ingest <path> | Index a directory (Run this first!) |
| ask "<query>" | Chat with your codebase |
| test <path> | Generate a unit test skeleton |
| doc <path> | Generate Markdown documentation |
| refactor <path> | Suggest code improvements |
| end | Power down the agent |

🌐 Usage 2: Global OS Integration (PowerShell)
Add this to your $PROFILE to run agent-start from any folder:

PowerShell
function agent-start {
    $OriginalLocation = Get-Location
    Set-Location "E:\Agents\ai_engineering_agent"
    & ".\.venv\Scripts\Activate.ps1"
    uv run python main.py start
    Set-Location $OriginalLocation
}
🔌 Usage 3: IDE Integration (Continue.dev)
Start the server: uv run python api.py

Add this to your config.json in VS Code:

JSON
{
  "title": "Local LangGraph Agent",
  "provider": "openai",
  "model": "local-agent",
  "apiBase": "http://127.0.0.1:8000/v1"
}

---
```
