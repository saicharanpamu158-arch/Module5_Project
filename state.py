from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages


# STEP 1: Define State (same pattern used in class)
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    agent: str
    task: dict
    approved: bool
