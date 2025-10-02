"""
Hackathon in a Box - AI-Powered Hackathon Project Generator

A comprehensive system that orchestrates 6 specialized AI agents to generate
complete hackathon projects from initial idea to final presentation.
"""

__version__ = "1.0.0"
__author__ = "Hackathon in a Box Team"
__email__ = "hello@hackathon-in-a-box.ai"
__description__ = "AI-Powered Hackathon Project Generator using LangGraph"

# Core imports for easy access
from .config import Config, get_default_config
from .orchestrator import HackathonOrchestrator
from .models.state import HackathonState, ProjectPhase, AgentResult

# Agent imports
from .agents.researcher import ResearcherAgent
from .agents.product_manager import ProductManagerAgent
from .agents.designer import DesignerAgent
from .agents.developer import DeveloperAgent
from .agents.presenter import PresenterAgent
from .agents.redteam import RedTeamAgent

# Tool imports
from .tools.jira_adapter import JiraAdapter
from .tools.github_adapter import GitHubAdapter
from .tools.docs_adapter import DocsAdapter

__all__ = [
    # Core classes
    "Config",
    "get_default_config",
    "HackathonOrchestrator",
    "HackathonState",
    "ProjectPhase",
    "AgentResult",
    
    # Agents
    "ResearcherAgent",
    "ProductManagerAgent",
    "DesignerAgent",
    "DeveloperAgent",
    "PresenterAgent",
    "RedTeamAgent",
    
    # Tools
    "JiraAdapter",
    "GitHubAdapter", 
    "DocsAdapter",
    
    # Metadata
    "__version__",
    "__author__",
    "__email__",
    "__description__"
]


def create_orchestrator(config_path=None, **config_overrides):
    """
    Create a configured HackathonOrchestrator instance.
    
    Args:
        config_path: Optional path to configuration file
        **config_overrides: Configuration values to override
    
    Returns:
        HackathonOrchestrator: Configured orchestrator instance
    """
    if config_path:
        from pathlib import Path
        config = Config.from_file(Path(config_path))
    else:
        config = get_default_config()
    
    # Apply overrides
    for key, value in config_overrides.items():
        if hasattr(config, key):
            setattr(config, key, value)
        elif hasattr(config.llm, key):
            setattr(config.llm, key, value)
    
    return HackathonOrchestrator(config)


async def generate_hackathon_project(
    project_idea: str,
    project_name: str = None,
    target_audience: str = None,
    constraints: dict = None,
    config_path: str = None,
    **config_overrides
):
    """
    High-level function to generate a complete hackathon project.
    
    Args:
        project_idea: The initial project idea or description
        project_name: Optional project name
        target_audience: Optional target audience description
        constraints: Optional constraints dictionary
        config_path: Optional path to configuration file
        **config_overrides: Configuration values to override
    
    Returns:
        HackathonState: Final state with all deliverables
    """
    orchestrator = create_orchestrator(config_path, **config_overrides)
    
    return await orchestrator.orchestrate_hackathon(
        project_idea=project_idea,
        project_name=project_name,
        target_audience=target_audience,
        constraints=constraints or {}
    )


# Convenience function for quick testing
async def quick_generate(idea: str, **kwargs):
    """
    Quick generation function for testing and simple use cases.
    
    Args:
        idea: Project idea
        **kwargs: Additional parameters for generate_hackathon_project
    
    Returns:
        HackathonState: Final project state
    """
    return await generate_hackathon_project(idea, **kwargs)
