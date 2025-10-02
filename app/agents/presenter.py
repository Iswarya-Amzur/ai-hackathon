"""
Presenter agent for creating specifications and presentation materials.
"""

import os
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState
from ..tools.docs_tool import DocsTool

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute presentation phase to create specs and pitch materials.
    
    Args:
        state: Current hackathon state with challenge and research
        
    Returns:
        Updated state with spec and presentation paths
    """
    try:
        # Generate product spec and pitch content
        spec_content, pitch_bullets = _generate_presentation_content(state)
        
        # Create documentation using DocsTool
        docs_tool = DocsTool()
        
        # Write product specification
        spec_title = f"Product Spec: {state.challenge[:50]}"
        spec_path = docs_tool.write_spec(spec_title, spec_content)
        
        # Create pitch deck
        pitch_title = f"Pitch: {state.challenge[:30]}"
        slides_path = docs_tool.make_pitch_deck(pitch_title, pitch_bullets)
        
        # Update state with results
        state.spec_md_path = spec_path
        state.slides_path = slides_path
        state.approvals['presenter'] = True
        
        logger.info(f"Presentation materials created - Spec: {spec_path}, Slides: {slides_path}")
        return state
        
    except Exception as e:
        logger.error(f"Presenter agent failed: {e}")
        return state


def _generate_presentation_content(state: HackathonState) -> tuple[str, list[str]]:
    """Generate product spec and pitch content using LLM."""
    model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    llm = ChatOpenAI(
        model=model_name,
        temperature=0.4,
        max_tokens=2000
    )
    
    # Generate product specification
    spec_content = _generate_product_spec(llm, state)
    
    # Generate pitch bullets
    pitch_bullets = _generate_pitch_bullets(llm, state)
    
    return spec_content, pitch_bullets


def _generate_product_spec(llm: ChatOpenAI, state: HackathonState) -> str:
    """Generate detailed product specification."""
    system_prompt = (
        "You are a product manager writing a comprehensive product specification.\n"
        "Create a well-structured markdown document with these sections:\n"
        "1. Problem Statement\n"
        "2. Target Users\n"
        "3. Goals & Success Metrics\n"
        "4. Key User Flows\n"
        "5. MVP Scope\n"
        "6. Risks & Mitigation\n\n"
        "Be specific and actionable. Use bullet points and clear headings."
    )
    
    context = f"Challenge: {state.challenge}"
    if state.research:
        context += f"\n\nResearch findings: {state.research[:500]}..."
    if state.jira_tasks:
        context += f"\n\nPlanned tasks: {', '.join(state.jira_tasks[:5])}..."
    
    human_prompt = f"Write a product specification for:\n\n{context}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    
    logger.info("Generating product specification...")
    response = llm.invoke(messages)
    
    return response.content


def _generate_pitch_bullets(llm: ChatOpenAI, state: HackathonState) -> list[str]:
    """Generate pitch deck bullet points."""
    system_prompt = (
        "You are creating a compelling pitch deck for a hackathon project.\n"
        "Generate 5-8 concise, impactful bullet points that would work well on slides.\n"
        "Focus on: problem, solution, market opportunity, key features, competitive advantage.\n"
        "Each bullet should be one clear sentence that tells the story.\n"
        "Output only the bullet points, one per line, without bullet markers."
    )
    
    context = f"Challenge: {state.challenge}"
    if state.research:
        context += f"\n\nKey insights: {state.research[:300]}..."
    
    human_prompt = f"Create pitch bullets for:\n\n{context}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    
    logger.info("Generating pitch bullets...")
    response = llm.invoke(messages)
    
    # Parse response into bullet list
    bullets = []
    for line in response.content.strip().split('\n'):
        line = line.strip()
        if line and not line.startswith('#'):
            # Remove any existing bullet markers
            line = line.lstrip('•-*').strip()
            if line:
                bullets.append(line)
    
    # Ensure we have at least 5 bullets
    if len(bullets) < 5:
        bullets.extend([
            "Addresses a real market need with innovative approach",
            "Built with modern technology stack for scalability",
            "Clear path to user acquisition and growth",
            "Strong team execution and delivery capability",
            "Ready for immediate market validation and feedback"
        ])
    
    return bullets[:8]  # Limit to 8 bullets max
