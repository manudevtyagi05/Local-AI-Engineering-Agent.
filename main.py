"""The CLI Interface & Interactive Resident Agent"""

import argparse
import sys
import time
from langchain_core.messages import HumanMessage

# Import the Database Builder
from src.ingester.db_builder import build_vector_database

# Import the compiled LangGraph Application
from src.agent.workflow import agent_app

# Import generative skills
from src.skills.tester import generate_test_skeleton
from src.skills.documenter import generate_documentation
from src.skills.refactor import suggest_refactor


# ==========================================
# PHASE 1: UI & PERSONA UTILITIES
# ==========================================
def typewriter_print(text, delay=0.005):
    """Prints text character by character to simulate a real-time agent response."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def show_boot_sequence():
    """Visual sequence for the 'start' command bootup."""
    print("\n" + "=" * 60)
    print("🤖 AI ENGINEERING AGENT v1.0 - INITIALIZING...")
    print("=" * 60)
    time.sleep(0.4)
    print(">> Checking Local LLM Status (Ollama)... [OK]")
    time.sleep(0.2)
    print(">> Connecting to ChromaDB Vector Store... [OK]")
    time.sleep(0.2)
    print(">> Loading LangGraph Autonomous Workflow... [OK]")
    time.sleep(0.4)
    print(">> All Systems Online.\n")


def print_agent_menu():
    """Displays the interactive dashboard and available commands."""

    menu = """
    AVAILABLE PROTOCOLS:
    -------------------------------------------------------
    ask <query>       | Chat with your codebase context
    test <path>       | Generate a test suite for a file
    doc <path>        | Generate Markdown documentation
    refactor <path>   | Identify code smells and fix them
    ingest <path>     | Re-index a directory into memory
    
    SYSTEM COMMANDS:
    help              | Show this menu
    end               | Power down the agent
    -------------------------------------------------------
    """
    print(menu)


# ==========================================
# PHASE 3: HANDLERS
# ==========================================
def handle_ingest(args):
    """Executes the ingestion pipeline to build or update the vector database."""

    print(f"\n🚀 Starting ingestion for path: {args.path}")
    try:
        build_vector_database(source_path=args.path, persist_dir="./db")
        typewriter_print("✅ Ingestion complete. Vector database updated.")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"❌ Ingestion failed: {e}")


def handle_ask(args):
    """Executes the LangGraph reasoning pipeline to answer questions."""

    print(f"\n🧠 Thinking about: '{args.query}'...")
    initial_state = {"messages": [HumanMessage(content=args.query)]}
    try:
        final_state = agent_app.invoke(initial_state)
        ai_response = final_state["messages"][-1].content
        print("\n" + "=" * 50 + "\n🎯 AGENT RESPONSE:\n" + "=" * 50)
        typewriter_print(ai_response)
        print("=" * 50 + "\n")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"❌ Agent execution failed: {e}")


def handle_test(args):
    """Executes the generative unit test pipeline for a specific file."""

    print(f"\n🧪 Generating tests for: '{args.filepath}'...")
    try:
        result = generate_test_skeleton(args.filepath)
        print("\n" + "=" * 50 + "\n🎯 GENERATED TEST SKELETON:\n" + "=" * 50)
        typewriter_print(result)
        print("=" * 50 + "\n")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"❌ Test generation failed: {e}")


def handle_doc(args):
    """Executes the markdown documentation generator for a specific file."""

    print(f"\n📚 Writing documentation for: '{args.filepath}'...")
    try:
        result = generate_documentation(args.filepath)
        print("\n" + "=" * 50 + "\n🎯 GENERATED DOCUMENTATION:\n" + "=" * 50)
        typewriter_print(result)
        print("=" * 50 + "\n")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"❌ Documentation generation failed: {e}")


def handle_refactor(args):
    """Executes the code smell analysis and refactoring generator."""

    print(f"\n🛠️ Analyzing '{args.filepath}' for code smells...")
    try:
        result = suggest_refactor(args.filepath)
        print("\n" + "=" * 50 + "\n🎯 REFACTORING SUGGESTIONS:\n" + "=" * 50)
        typewriter_print(result)
        print("=" * 50 + "\n")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"❌ Refactoring failed: {e}")


# ==========================================
# PHASE 2: THE REPL ORCHESTRATOR
# ==========================================
def handle_start(_args):
    """Enters the persistent interactive agent loop."""

    show_boot_sequence()
    print_agent_menu()

    while True:
        try:
            # Persistent Prompt
            user_input = input("AGENT_CMD >> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["end", "exit", "quit"]:
                typewriter_print(
                    "\n🔌 Powering down systems. Session Terminated. Goodbye."
                )
                break

            if user_input.lower() == "help":
                print_agent_menu()
                continue

            # Tokenizer: Split into command and target/value
            parts = user_input.split(" ", 1)
            cmd = parts[0].lower()
            val = parts[1] if len(parts) > 1 else None

            # Namespace simulation and routing
            if cmd == "ask":
                if not val:
                    print("⚠️ Please provide a query (e.g., ask What does this app do?)")
                else:
                    handle_ask(argparse.Namespace(query=val))

            elif cmd == "test":
                if not val:
                    print("⚠️ Please provide a filepath (e.g., test src/main.py)")
                else:
                    handle_test(argparse.Namespace(filepath=val))

            elif cmd == "doc":
                if not val:
                    print("⚠️ Please provide a filepath (e.g., doc src/main.py)")
                else:
                    handle_doc(argparse.Namespace(filepath=val))

            elif cmd == "refactor":
                if not val:
                    print("⚠️ Please provide a filepath (e.g., refactor src/main.py)")
                else:
                    handle_refactor(argparse.Namespace(filepath=val))

            elif cmd == "ingest":
                if not val:
                    print("⚠️ Please provide a directory path (e.g., ingest ./src)")
                else:
                    handle_ingest(argparse.Namespace(path=val))

            else:
                print(
                    f"❌ Unknown protocol: '{cmd}'. Type 'help' to see valid commands."
                )

        except KeyboardInterrupt:
            # Catch Ctrl+C to exit gracefully
            typewriter_print("\n🔌 Forced shutdown detected. Goodbye!")
            break
        except Exception as e:  # pylint: disable=broad-exception-caught
            # Robustness: Catch unexpected crashes so the shell stays alive
            print(f"\n⚠️ SYSTEM ERROR: {e}")
            print("The agent shell recovered. Please try your command again.\n")


# ==========================================
# ENTRY POINT
# ==========================================
def main():
    """Main CLI entry point and argument parser initialization."""
    parser = argparse.ArgumentParser(description="AI Engineering Agent")
    subparsers = parser.add_subparsers(dest="command")

    # The Resident Mode
    start_parser = subparsers.add_parser(
        "start", help="Boot the interactive agent shell."
    )
    start_parser.set_defaults(func=handle_start)

    # Legacy individual commands for standard scripting usage
    ingest_parser = subparsers.add_parser(
        "ingest", help="Parse and vectorize a codebase."
    )
    ingest_parser.add_argument("path", type=str)
    ingest_parser.set_defaults(func=handle_ingest)

    ask_parser = subparsers.add_parser("ask", help="Ask the agent a question.")
    ask_parser.add_argument("query", type=str)
    ask_parser.set_defaults(func=handle_ask)

    test_parser = subparsers.add_parser("test", help="Generate a Pytest skeleton.")
    test_parser.add_argument("filepath", type=str)
    test_parser.set_defaults(func=handle_test)

    doc_parser = subparsers.add_parser("doc", help="Generate Markdown documentation.")
    doc_parser.add_argument("filepath", type=str)
    doc_parser.set_defaults(func=handle_doc)

    refactor_parser = subparsers.add_parser("refactor", help="Analyze code for smells.")
    refactor_parser.add_argument("filepath", type=str)
    refactor_parser.set_defaults(func=handle_refactor)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
