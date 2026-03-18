"""Graph state definition"""

from typing import Annotated, List, TypedDict, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Represents the state of our AI Engineering Agent.
    This dictionary is passed between every node in the LangGraph workflow.
    """

    # The 'messages' key holds the conversation history.
    # The `add_messages` reducer function is crucial: it tells LangGraph to
    # APPEND new messages to the list rather than overwriting the whole list.
    messages: Annotated[List[BaseMessage], add_messages]

    # Tracks the code snippets found in the local ChromaDB vector store.
    # We define this as a list of strings as requested.
    context: List[str]

    # Tracks the specific file path the agent is currently analyzing.
    # Using Optional[str] means it can start as None.
    current_file: Optional[str]
