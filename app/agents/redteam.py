"""
Red Team agent for critical review and quality assurance.
"""

import os
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute red team review phase for critical assessment.
    
    Args:
        state: Current hackathon state with all project deliverables
        
    Returns:
        Updated state with feedback and approval status
    """
    try:
        # Generate critical review using LLM
        review_feedback = _generate_critical_review(state)
        
        # Update state with feedback
        state.feedback.append(review_feedback)
        state.iteration += 1
        
        # Check for approval
        if 'APPROVE' in review_feedback.upper():
            state.approvals['redteam'] = True
            logger.info("Red team approved the project")
        else:
            logger.info("Red team identified issues requiring attention")
        
        logger.info(f"Red team review completed (iteration {state.iteration})")
        return state
        
    except Exception as e:
        logger.error(f"Red team agent failed: {e}")
        return state


def _generate_critical_review(state: HackathonState) -> str:
    """Generate critical review using LLM."""
    model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    llm = ChatOpenAI(
        model=model_name,
        temperature=0.2,  # Lower temperature for more focused criticism
        max_tokens=1500
    )
    
    system_prompt = (
        "You are a critical reviewer conducting a thorough red team assessment of a hackathon project.\n"
        "Analyze the project comprehensively and provide:\n"
        "1. RISKS: Technical, business, and execution risks\n"
        "2. MISSING PIECES: What's incomplete or overlooked\n"
        "3. ACCEPTANCE CHECKS: Key criteria for project readiness\n"
        "4. RECOMMENDATIONS: Specific improvements needed\n\n"
        "Be thorough but constructive. If the project meets hackathon standards and "
        "addresses the core challenge adequately, end your review with 'APPROVE'.\n"
        "Only approve if the project is genuinely ready for presentation."
    )
    
    # Build comprehensive context for review
    context = _build_review_context(state)
    
    human_prompt = f"Conduct a critical review of this hackathon project:\n\n{context}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    
    logger.info("Conducting red team critical review...")
    response = llm.invoke(messages)
    
    return response.content


def _build_review_context(state: HackathonState) -> str:
    """Build comprehensive context for red team review."""
    context_parts = []
    
    # Core challenge
    context_parts.append(f"CHALLENGE: {state.challenge}")
    
    # Research findings
    if state.research:
        context_parts.append(f"RESEARCH: {state.research[:400]}...")
    
    # Development status
    if state.repo_url:
        context_parts.append(f"REPOSITORY: {state.repo_url}")
        if state.code_paths:
            context_parts.append(f"CODE FILES: {', '.join(state.code_paths[:5])}")
    
    # Design assets
    if state.design_assets:
        context_parts.append(f"DESIGN ASSETS: {len(state.design_assets)} files created")
        if state.design_notes:
            context_parts.append(f"DESIGN NOTES: {state.design_notes}")
    
    # Project management
    if state.jira_epic_url:
        context_parts.append(f"PROJECT EPIC: {state.jira_epic_url}")
    if state.jira_tasks:
        context_parts.append(f"PLANNED TASKS: {len(state.jira_tasks)} tasks")
    
    # Documentation
    if state.spec_md_path:
        context_parts.append(f"SPECIFICATION: {state.spec_md_path}")
    if state.slides_path:
        context_parts.append(f"PRESENTATION: {state.slides_path}")
    
    # Previous feedback
    if state.feedback:
        context_parts.append(f"PREVIOUS REVIEWS: {len(state.feedback)} iterations")
    
    # Current approvals
    approvals = [k for k, v in state.approvals.items() if v]
    if approvals:
        context_parts.append(f"CURRENT APPROVALS: {', '.join(approvals)}")
    
    return "\n\n".join(context_parts)
