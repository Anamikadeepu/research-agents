"""Connects the agents into a LangGraph workflow.

planner -> human_review (pause: user edits questions) -> researcher -> summarizer
        -> writer -> reviewer --approved--> finalize -> END
                        |
                        +-- missing info --> researcher
                        +-- needs rewrite --> writer
"""
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from .nodes import (finalize, human_review, planner, researcher, reviewer,
                    route_after_review, summarizer, writer)
from .state import ResearchState


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("planner", planner)
    g.add_node("human_review", human_review)
    g.add_node("researcher", researcher)
    g.add_node("summarizer", summarizer)
    g.add_node("writer", writer)
    g.add_node("reviewer", reviewer)
    g.add_node("finalize", finalize)

    g.add_edge(START, "planner")
    g.add_edge("planner", "human_review")
    g.add_edge("human_review", "researcher")
    g.add_edge("researcher", "summarizer")
    g.add_edge("summarizer", "writer")
    g.add_edge("writer", "reviewer")
    g.add_conditional_edges(
        "reviewer",
        route_after_review,
        {"researcher": "researcher", "writer": "writer", "finalize": "finalize"},
    )
    g.add_edge("finalize", END)

    # The checkpointer saves the state after every step. That is what lets the
    # graph pause at human_review and continue later from the same point.
    return g.compile(checkpointer=InMemorySaver())
