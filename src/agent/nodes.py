"""The logic for each step"""

import json
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, AIMessage
from langgraph.prebuilt import ToolNode

from src.agent.state import AgentState
from src.tools.retriever import search_codebase

tools = [search_codebase]
tool_node = ToolNode(tools)


def agent_node(state: AgentState):
    print("🧠 [Node: Agent] Thinking...")

    llm = ChatOllama(
        model="qwen2.5-coder:1.5b",
        base_url="http://localhost:11434",
        temperature=0.2,
        num_ctx=2048,
    )

    # 🌟 THE INFINITE LOOP FIX 🌟
    # Check the type of the very last message in the state
    last_message = state["messages"][-1] if state["messages"] else None

    # If the last message was a Tool result, we FORCE the LLM to answer.
    if last_message and last_message.type == "tool":
        print("💡 [Node: Agent] Reading search results and generating answer...")

        # We DO NOT bind the tools here. This physically prevents another tool call.
        llm_to_use = llm

        system_prompt = """You are an expert Staff Software Engineer.
        Read the tool results in the conversation history and answer the user's question.
        Answer directly in plain text. DO NOT output JSON.
        """
    else:
        # First pass: Bind the tools so it can search
        llm_to_use = llm.bind_tools(tools)

        system_prompt = """You are an expert Staff Software Engineer.
        You have access to a tool called 'search_codebase'. 
        If the user asks a question about their code, YOU MUST USE THE TOOL first.
        """

    # Combine the dynamic prompt with the chat history
    messages = [SystemMessage(content=system_prompt)] + state["messages"]

    # 1. Get the raw response from the LLM
    response = llm_to_use.invoke(messages)

    # 2. --- THE LOCAL LLM PATCH ---
    # We only run the interceptor if we actually gave the LLM the tools
    if last_message is None or last_message.type != "tool":
        if not getattr(response, "tool_calls", None):
            content = response.content
            if "search_codebase" in content and "{" in content:
                start = content.find("{")
                end = content.rfind("}")

                if start != -1 and end != -1:
                    json_str = content[start : end + 1]
                    try:
                        tool_data = json.loads(json_str)
                        args = tool_data.get("arguments", tool_data.get("args", {}))

                        print(f"🔧 [Intercept] Tool trigger detected for query: {args}")

                        patched_msg = AIMessage(
                            content="",
                            tool_calls=[
                                {
                                    "name": "search_codebase",
                                    "args": args,
                                    "id": "call_local_123",
                                }
                            ],
                        )
                        return {"messages": [patched_msg]}
                    except json.JSONDecodeError as e:
                        print(f"⚠️ [Debug] Failed to parse LLM JSON: {e}")

    # 3. Return the normal response
    return {"messages": [response]}
