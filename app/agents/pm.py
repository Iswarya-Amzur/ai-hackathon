"""Product Manager Agent with Enhanced JSON Parsing."""

import json
import logging
import os
import re
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from ..state import HackathonState
from ..tools.jira_tool import JiraTool

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """Product Manager Agent - creates 2-week project plan."""
    try:
        # Generate project plan using LLM
        epic_summary, tasks = _generate_project_plan(state)
        
        # Update state
        state.epic = epic_summary
        state.tasks = tasks
        
        # Create Jira plan
        jira_tool = JiraTool()
        epic_url, task_urls = jira_tool.create_plan(epic_summary, tasks)
        
        # Handle Jira disabled case - ensure we have valid URLs/tasks
        if epic_url is None:
            epic_url = "https://jira.local/disabled"
        
        # Ensure task_urls are strings, not None
        if task_urls and all(isinstance(url, str) for url in task_urls):
            state.jira_tasks = task_urls
        else:
            # Create mock task URLs when Jira is disabled
            state.jira_tasks = [f"https://jira.local/task-{i+1}" for i in range(len(tasks))]
        
        # Update state with results
        state.jira_epic_url = epic_url
        
        logger.info(f"Project plan created - Epic: {epic_url}, Tasks: {len(task_urls)}")
        return state
        
    except Exception as e:
        logger.error(f"Product Manager agent failed: {e}")
        return state


def _generate_project_plan(state: HackathonState) -> tuple[str, list[str]]:
    """Generate project plan using LLM with robust JSON parsing."""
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
        
        try:
            response = llm.invoke(messages).content
            logging.info(f"PM Raw response: {response[:200]}...")
            
            # Parse the response with robust error handling
            result = _parse_plan_response(response)
            if result and result[0] and result[1]:  # Validate we have epic and tasks
                return result
            
            # If parsing failed, retry with improved prompt
            retry_messages = [
                SystemMessage(content=system_prompt + "\nPREVIOUS ATTEMPT FAILED - ENSURE PERFECT JSON SYNTAX"),
                HumanMessage(content=human_prompt)
            ]
            
            response = llm.invoke(retry_messages).content
            result = _parse_plan_response(response)
            if result and result[0] and result[1]:
                return result
            
            # Final fallback with explicit example
            fallback_messages = [
                SystemMessage(content=system_prompt + '\nEXAMPLE OUTPUT:\n{"epic": "Build Weather App", "tasks": ["Setup Flask", "Create UI", "Add API", "Test", "Deploy"]}'),
                HumanMessage(content=human_prompt)
            ]
            
            response = llm.invoke(fallback_messages).content
            result = _parse_plan_response(response)
            if result and result[0] and result[1]:
                return result
            
            logger.error("All PM response parsing attempts failed")
            return _create_default_plan(state)
        except Exception as e:
            logger.error(f"PM LLM invocation failed: {e}")
            return _create_default_plan(state)
        
    except Exception as e:
        logger.error(f"LLM plan generation failed: {e}")
        return _create_default_plan(state)


def _parse_plan_response(response_content: str) -> tuple[str, list[str]]:
    """Parse LLM response to extract project plan with multiple strategies."""
    try:
        response_content = response_content.strip()
        
        # Strategy 1: Direct JSON parsing
        json_data = _extract_json_from_pm_response(response_content)
        if json_data:
            epic = json_data.get('epic', '')
            tasks = json_data.get('tasks', [])
            if epic and tasks and isinstance(tasks, list):
                return epic, tasks
        
        # Strategy 2: Pattern-based extraction
        epic, tasks = _extract_plan_pattern(response_content)
        if epic and tasks:
            return epic, tasks
        
        logger.warning("All PM parsing strategies failed")
        return None, None
        
    except Exception as e:
        logger.error(f"PM response parsing error: {e}")
        return None, None


def _extract_json_from_pm_response(response: str) -> dict:
    """Extract JSON from PM response using multiple methods."""
    try:
        # Method 1: Direct parsing
        response = response.strip()
        
        # Remove markdown formatting
        if response.startswith('```'):
            lines = response.split('\n')
            json_lines = []
            for line in lines:
                if line.strip().startswith('```') or line.strip().startswith('json'):
                    continue
                if line.strip() and not line.strip().startswith('```'):
                    json_lines.append(line)
            response = '\n'.join(json_lines).strip()
        
        # Method 2: Try to find JSON object in text
        if not response.startswith('{'):
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end > start:
                response = response[start:end]
        
        # Fix common JSON issues
        response = _fix_pm_json_issues(response)
        
        return json.loads(response)
        
    except (json.JSONDecodeError, ValueError, KeyError) as e:
        logger.debug(f"PM JSON extraction failed: {e}")
        return None


def _fix_pm_json_issues(text: str) -> str:
    """Fix common JSON formatting issues in PM responses."""
    # Remove trailing commas
    text = re.sub(r',\s*}', '}', text)
    text = re.sub(r',\s*]', ']', text)
    
    # Fix single quotes to double quotes
    text = re.sub(r"(?<!\\)'([^']*?)(?<!\\)'", r'"\1"', text)
    
    # Escape unescaped quotes in strings
    text = re.sub(r'"([^"]*?)"([^,}\]]*?)"', r'"\1\\\"\2"', text)
    
    return text


def _extract_plan_pattern(response: str) -> tuple[str, list[str]]:
    """Extract plan using pattern matching as fallback."""
    try:
        epic_match = re.search(r'epic["\s]*:["s]*(.*?)["s]*[,}]', response, re.IGNORECASE)
        epic = epic_match.group(1).strip('"') if epic_match else ""
        
        # Extract tasks array
        tasks_match = re.search(r'tasks["\s]*:["s]*\[(.*?)\]', response, re.DOTALL | re.IGNORECASE)
        tasks = []
        if tasks_match:
            tasks_content = tasks_match.group(1)
            # Split by comma and clean each task
            for task in tasks_content.split(','):
                task = task.strip().strip('"').strip()
                if task:
                    tasks.append(task)
        
        return epic, tasks if epic and tasks else (None, None)
        
    except Exception as e:
        logger.debug(f"Pattern extraction failed: {e}")
        return None, None


def _create_default_plan(state: HackathonState) -> tuple[str, list[str]]:
    """Create a default project plan when LLM parsing fails."""
    logger.info("Creating default project plan as fallback")
    
    epic = f"Hackathon Project: {state.challenge[:50]}..."
    tasks = [
        "Set up project environment and dependencies",
        "Create basic application structure",
        "Implement core functionality",
        "Add user interface components",
        "Integrate external APIs if needed",
        "Write unit tests and documentation",
        "Deploy application to cloud platform",
        "Prepare presentation materials"
    ]
    
    return epic, tasks