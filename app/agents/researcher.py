"""
Researcher agent for market analysis and feature identification.
"""

import os
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute research phase to analyze market and identify key features.
    
    Args:
        state: Current hackathon state containing the challenge
        
    Returns:
        Updated state with research findings
    """
    try:
        # Get model configuration from environment
        model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        
        # Initialize LLM with low temperature for focused output
        llm = ChatOpenAI(
            model=model_name,
            temperature=0.2,
            max_tokens=1000
        )
        
        # Define system prompt for research analysis
        system_prompt = (
            "You are a product researcher. Produce a 3-section output:\n"
            "1. Competitor scan (short overview of existing solutions)\n"
            "2. User pain points (bulleted list of key problems)\n"
            "3. Five must-have features (bulleted list of essential capabilities)\n\n"
            "Keep each section focused and actionable."
        )
        
        # Create human message with the challenge
        human_prompt = f"Analyze this hackathon challenge:\n\n{state.challenge}"
        
        # Prepare messages
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        logger.info("Running research analysis...")
        
        # Get LLM response
        response = llm.invoke(messages)
        research_content = response.content
        
        # Update state with research findings
        state.research = research_content
        
        logger.info("Research analysis completed successfully")
        return state
        
    except Exception as e:
        logger.error(f"Research agent failed: {e}")
        # Return state unchanged on error
        return state
