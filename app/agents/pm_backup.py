"""
Product Manager agent for project planning and task management.
"""

import os
import json
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState
from ..tools.jira_tool import JiraTool

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute product management phase to create project plan and tasks.
    
    Args:
        state: Current hackathon state with challenge and research
        
    Returns:
        Updated state with Jira epic and tasks
    """
    try:
        # Generate project plan using LLM
        epic_summary, tasks = _generate_project_plan(state)
        
        # Create Jira plan
        jira_tool = JiraTool()
        epic_url, task_urls = jira_tool.create_plan(epic_summary, tasks)
        
        # Update state with results
        state.jira_epic_url = epic_url
        state.jira_tasks = task_urls
        
        logger.info(f"Project plan created - Epic: {epic_url}, Tasks: {len(task_urls)}")
        return state
        
    except Exception as e:
        logger.error(f"Product Manager agent failed: {e}")
        return state


def _generate_project_plan(state: HackathonState) -> tuple[str, list[str]]:
    """Generate project plan using LLM."""
    try:
        model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        llm = ChatOpenAI(
            model=model_name,
            temperature=0.3,
            max_tokens=1000
        )
        
        system_prompt = (
            "You are a product manager creating a 2-week hackathon project plan.\n"
            "CRITICAL JSON OUTPUT REQUIREMENTS:\n"
            "1. Output ONLY valid JSON - no explanatory text\n"
            "2. Use double quotes for all strings\n"
            "3. Validate JSON syntax before responding\n"
            "4. Must have exactly 'epic' and 'tasks' fields\n\n"
            "EXACT FORMAT REQUIRED:\n"
            '{"epic": "Epic title summarizing the project", "tasks": ["Task 1", "Task 2", "Task 3"]}\n\n'
            "Include 5-8 specific, actionable tasks for a 2-week sprint.\n"
            "Tasks should cover: setup, core features, testing, documentation, presentation prep."
        )
        
        context = f"Challenge: {state.challenge}"
        if state.research:
            context += f"\n\nResearch insights: {state.research[:400]}..."
        
        human_prompt = f"Create a 2-week project plan for:\n\n{context}"
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        logger.info("Generating project plan with LLM...")
        response = llm.invoke(messages)
        
        # Parse JSON response
        return _parse_plan_response(response.content)
        
    except Exception as e:
        logger.error(f"LLM plan generation failed: {e}")
        return _create_default_plan(state)


def _parse_plan_response(response_content: str) -> tuple[str, list[str]]:
    """Parse LLM response to extract project plan."""
    try:
        # Try to extract JSON from response
        response_content = response_content.strip()
        
        # Remove any markdown formatting
        if response_content.startswith('```'):
            lines = response_content.split('\n')
            json_lines = []
            in_json = False
            for line in lines:
                if line.strip().startswith('```'):
                    in_json = not in_json
                    continue
                if in_json:
                    json_lines.append(line)
            response_content = '\n'.join(json_lines)
        
        plan_data = json.loads(response_content)
        
        if not isinstance(plan_data, dict) or 'epic' not in plan_data or 'tasks' not in plan_data:
            raise ValueError("Invalid plan structure")
        
        epic = plan_data['epic']
        tasks = plan_data['tasks']
        
        if not isinstance(tasks, list) or not tasks:
            raise ValueError("Tasks must be a non-empty list")
        
        logger.info(f"Successfully parsed plan: {epic} with {len(tasks)} tasks")
        return epic, tasks
        
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to parse plan JSON: {e}")
        logger.debug(f"Response content: {response_content[:200]}...")
        raise


def _create_default_plan(state: HackathonState) -> tuple[str, list[str]]:
    """Create a default project plan when LLM parsing fails."""
    logger.info("Creating default project plan as fallback")
    
    epic = f"Hackathon Project: {state.challenge[:50]}..."
    
    tasks = [
        "Set up development environment and repository structure",
        "Implement core functionality and main features",
        "Create user interface and basic styling",
        "Add data persistence and API endpoints",
        "Implement user authentication and authorization",
        "Write unit tests and integration tests",
        "Create documentation and setup instructions",
        "Prepare demo presentation and deployment"
    ]
    
    return epic, tasks
