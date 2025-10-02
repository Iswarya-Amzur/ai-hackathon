"""
Designer agent for creating wireframes and design assets.
"""

import os
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState
from ..util.io import write_text, safe_name

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute design phase to create wireframes and design assets.
    
    Args:
        state: Current hackathon state with challenge and research
        
    Returns:
        Updated state with design assets and notes
    """
    try:
        # Generate wireframe using LLM
        wireframe_html = _generate_wireframe(state)
        
        # Ensure we have valid HTML
        if not _is_valid_html(wireframe_html):
            wireframe_html = _wrap_in_html(wireframe_html, state.challenge)
        
        # Save wireframe to file
        wireframe_path = _save_wireframe(wireframe_html, state.challenge)
        
        # Update state with design assets
        state.design_assets.append(wireframe_path)
        state.design_notes = (
            "Generated low-fidelity wireframe with mobile-first responsive design. "
            "Includes basic layout structure and user interface elements based on "
            "challenge requirements and research findings."
        )
        
        logger.info(f"Design wireframe created: {wireframe_path}")
        return state
        
    except Exception as e:
        logger.error(f"Designer agent failed: {e}")
        return state


def _generate_wireframe(state: HackathonState) -> str:
    """Generate wireframe HTML using LLM."""
    model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    llm = ChatOpenAI(
        model=model_name,
        temperature=0.4,
        max_tokens=2000
    )
    
    system_prompt = (
        "You are a UX designer. Create a low-fidelity wireframe as self-contained HTML with inline CSS.\n"
        "Requirements:\n"
        "- Mobile-first responsive design\n"
        "- Use semantic HTML elements\n"
        "- Include all CSS inline in <style> tags\n"
        "- Simple, clean layout with placeholder content\n"
        "- Use basic colors (grays, whites) for wireframe aesthetic\n"
        "- Include navigation, main content areas, and any relevant UI components\n"
        "Output ONLY the complete HTML document."
    )
    
    context = f"Challenge: {state.challenge}"
    if state.research:
        context += f"\n\nKey features from research: {state.research[:300]}..."
    
    human_prompt = f"Create a wireframe for:\n\n{context}"
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt)
    ]
    
    logger.info("Generating wireframe with LLM...")
    response = llm.invoke(messages)
    
    return response.content


def _is_valid_html(content: str) -> bool:
    """Check if content appears to be valid HTML."""
    content_lower = content.lower().strip()
    return (
        content_lower.startswith('<!doctype html') or
        content_lower.startswith('<html') or
        ('<html' in content_lower and '</html>' in content_lower)
    )


def _wrap_in_html(content: str, title: str) -> str:
    """Wrap non-HTML content in a minimal HTML page."""
    safe_title = safe_name(title).replace('-', ' ').title()
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{safe_title} - Wireframe</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .wireframe-content {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            white-space: pre-wrap;
        }}
        h1 {{
            color: #666;
            border-bottom: 2px solid #ddd;
            padding-bottom: 10px;
        }}
    </style>
</head>
<body>
    <h1>{safe_title} Wireframe</h1>
    <div class="wireframe-content">
{content}
    </div>
</body>
</html>"""


def _save_wireframe(html_content: str, challenge: str) -> str:
    """Save wireframe HTML to outputs directory and optionally convert to PNG."""
    # Create safe filename
    project_name = safe_name(challenge)
    filename = f"{project_name}-wireframe.html"
    filepath = f"outputs/design/{filename}"
    
    # Save to file
    saved_path = write_text(filepath, html_content)
    logger.info(f"Wireframe saved: {saved_path}")
    
    # Try to convert to PNG for easy sharing
    try:
        import asyncio
        import sys
        from pathlib import Path
        
        # Add tools directory to path
        tools_dir = Path(__file__).parent.parent.parent / "tools"
        if str(tools_dir) not in sys.path:
            sys.path.append(str(tools_dir))
        
        # Import and use converter
        from convert_html_to_png import convert_html_to_png
        
        png_path = asyncio.run(convert_html_to_png(
            saved_path, 
            saved_path.replace('.html', '.png'),
            width=1200,
            height=800
        ))
        
        if png_path:
            logger.info(f"PNG wireframe saved: {png_path}")
        
    except Exception as e:
        logger.debug(f"PNG conversion failed (optional): {e}")
        # Continue without PNG - it's optional
    
    return saved_path
