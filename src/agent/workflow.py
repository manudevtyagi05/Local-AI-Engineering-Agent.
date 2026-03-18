"""LangGraph construction"""

from langgraph.graph import StateGraph, START
from langgraph.prebuilt import tools_condition

from src.agent.state import AgentState
from src.agent.nodes import agent_node, tool_node


def create_agent_workflow():
    """
    Constructs the autonomous, cyclical LangGraph workflow.
    """
    print("⚙️  Building the autonomous LangGraph workflow...")

    workflow = StateGraph(AgentState)

    # 1. Add our two main nodes
    workflow.add_node("agent", agent_node)

    # 🌟 FIX 1: Rename the node from "action" to "tools"
    workflow.add_node("tools", tool_node)

    # 2. Set the entry point
    workflow.add_edge(START, "agent")

    # 3. Add Conditional Routing
    # 🌟 FIX 2: Because the node is now named "tools", we can drop the mapping dict!
    # tools_condition will automatically route to "tools" or END.
    workflow.add_conditional_edges("agent", tools_condition)

    # 4. Close the Loop
    # 🌟 FIX 3: Route from "tools" back to the "agent"
    workflow.add_edge("tools", "agent")

    app = workflow.compile()

    print("✅ Autonomous workflow compiled successfully!")
    return app


agent_app = create_agent_workflow()
