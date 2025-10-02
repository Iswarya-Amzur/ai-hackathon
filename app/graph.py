"""
LangGraph workflow definition for Hackathon in a Box.
"""

import logging
from typing import Literal
from langgraph.graph import StateGraph, END

from .state import HackathonState
from .agents import researcher, dev, designer, pm, presenter, redteam

logger = logging.getLogger(__name__)

# Maximum iterations before forcing completion
MAX_ITERS = 2


def researcher_node(state: HackathonState) -> HackathonState:
    """Wrapper for researcher agent."""
    logger.info("Executing researcher node")
    return researcher.run(state)


def dev_node(state: HackathonState) -> HackathonState:
    """Wrapper for dev agent."""
    logger.info("Executing dev node")
    return dev.run(state)


def designer_node(state: HackathonState) -> HackathonState:
    """Wrapper for designer agent."""
    logger.info("Executing designer node")
    return designer.run(state)


def pm_node(state: HackathonState) -> HackathonState:
    """Wrapper for pm agent."""
    logger.info("Executing pm node")
    return pm.run(state)


def presenter_node(state: HackathonState) -> HackathonState:
    """Wrapper for presenter agent."""
    logger.info("Executing presenter node")
    return presenter.run(state)


def redteam_node(state: HackathonState) -> HackathonState:
    """Wrapper for redteam agent."""
    logger.info("Executing redteam node")
    return redteam.run(state)


def should_continue(state: HackathonState) -> Literal["loop", "stop"]:
    """
    Determine whether to continue the workflow or stop.
    
    Args:
        state: Current hackathon state
        
    Returns:
        "loop" to continue iteration, "stop" to end workflow
    """
    # Check if project is approved by all required agents
    if state.approved():
        logger.info("Project approved by all agents - stopping workflow")
        return "stop"
    
    # Check if maximum iterations reached
    if state.iteration >= MAX_ITERS:
        logger.info(f"Maximum iterations ({MAX_ITERS}) reached - stopping workflow")
        return "stop"
    
    # Continue for another iteration
    logger.info(f"Continuing workflow (iteration {state.iteration + 1})")
    return "loop"


def build_graph() -> StateGraph:
    """
    Build and compile the LangGraph workflow.
    
    Returns:
        Compiled StateGraph ready for execution
    """
    # Create the graph
    workflow = StateGraph(HackathonState)
    
    # Add nodes for each agent
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("dev", dev_node)
    workflow.add_node("designer", designer_node)
    workflow.add_node("pm", pm_node)
    workflow.add_node("presenter", presenter_node)
    workflow.add_node("redteam", redteam_node)
    
    # Set entry point
    workflow.set_entry_point("researcher")
    
    # Add sequential edges for main workflow - CORRECTED ORDER
    workflow.add_edge("researcher", "designer")  # Designer runs 2nd to create wireframes
    workflow.add_edge("designer", "dev")         # Dev runs 3rd using wireframes
    workflow.add_edge("dev", "pm")
    workflow.add_edge("pm", "presenter")
    workflow.add_edge("presenter", "redteam")
    
    # Add conditional edge from redteam
    workflow.add_conditional_edges(
        "redteam",
        should_continue,
        {
            "loop": "researcher",  # Go back to start for another iteration
            "stop": END            # End the workflow
        }
    )
    
    # Compile the graph
    compiled_graph = workflow.compile()
    
    logger.info("LangGraph workflow compiled successfully")
    return compiled_graph
