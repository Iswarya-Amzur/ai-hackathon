"""
Jira integration tool for project management and task tracking.
"""

import os
import logging
from typing import List, Tuple, Optional

try:
    from jira import JIRA
    JIRA_AVAILABLE = True
except ImportError:
    # Mock class for when jira package is not available
    class JIRA:
        def __init__(self, *args, **kwargs):
            pass
    
    JIRA_AVAILABLE = False

logger = logging.getLogger(__name__)


class JiraTool:
    """Tool for creating Jira epics and tasks."""
    
    def __init__(self):
        """
        Initialize Jira client with environment variables.
        Sets enabled=False if required credentials are missing.
        """
        if not JIRA_AVAILABLE:
            self.enabled = False
            logger.warning("Jira package not available. Jira integration disabled.")
            return
            
        self.base_url = os.getenv("JIRA_BASE_URL")
        self.email = os.getenv("JIRA_EMAIL") 
        self.api_token = os.getenv("JIRA_API_TOKEN")
        self.project_key = os.getenv("JIRA_PROJECT_KEY")
        
        # Check if all required credentials are present
        self.enabled = all([
            self.base_url,
            self.email,
            self.api_token,
            self.project_key
        ])
        
        if not self.enabled:
            missing = []
            if not self.base_url: missing.append("JIRA_BASE_URL")
            if not self.email: missing.append("JIRA_EMAIL")
            if not self.api_token: missing.append("JIRA_API_TOKEN")
            if not self.project_key: missing.append("JIRA_PROJECT_KEY")
            
            logger.warning(
                f"Jira integration disabled - missing environment variables: {', '.join(missing)}"
            )
            self.jira = None
            return
        
        try:
            # Initialize Jira client
            self.jira = JIRA(
                server=self.base_url,
                basic_auth=(self.email, self.api_token)
            )
            
            # Test connection
            self.jira.myself()
            logger.info(f"Connected to Jira at {self.base_url}")
            
        except ImportError:
            logger.warning("Jira package not installed, disabling Jira integration")
            self.enabled = False
            self.jira = None
        except Exception as e:
            logger.error(f"Failed to connect to Jira: {e}")
            self.enabled = False
            self.jira = None
    
    def create_plan(
        self, 
        epic_summary: str, 
        tasks: List[str]
    ) -> Tuple[Optional[str], List[str]]:
        """
        Create an epic and associated tasks in Jira.
        
        Args:
            epic_summary: Summary for the epic
            tasks: List of task descriptions
            
        Returns:
            Tuple of (epic_url, task_urls) or (None, tasks) if disabled
        """
        if not self.enabled or not self.jira:
            logger.info("Jira integration disabled, returning task list as-is")
            return None, tasks
        
        try:
            # Create epic
            epic_issue = self._create_epic(epic_summary)
            epic_url = f"{self.base_url}/browse/{epic_issue.key}"
            logger.info(f"Created epic: {epic_url}")
            
            # Create tasks linked to epic
            task_urls = []
            for task_summary in tasks:
                try:
                    task_issue = self._create_task(task_summary, epic_issue.key)
                    task_url = f"{self.base_url}/browse/{task_issue.key}"
                    task_urls.append(task_url)
                    logger.info(f"Created task: {task_url}")
                except Exception as e:
                    logger.error(f"Failed to create task '{task_summary}': {e}")
                    # Add original task text as fallback
                    task_urls.append(task_summary)
            
            return epic_url, task_urls
            
        except Exception as e:
            logger.error(f"Failed to create Jira plan: {e}")
            return None, tasks
    
    def _create_epic(self, summary: str):
        """Create an epic issue in Jira."""
        issue_dict = {
            'project': {'key': self.project_key},
            'summary': summary,
            'description': f'Epic created by Hackathon in a Box\n\nSummary: {summary}',
            'issuetype': {'name': 'Epic'},
        }
        
        # Add epic name field if it exists
        try:
            # Try to find the epic name field (varies by Jira configuration)
            fields = self.jira.fields()
            epic_name_field = None
            
            for field in fields:
                if field['name'].lower() in ['epic name', 'epic link']:
                    epic_name_field = field['id']
                    break
            
            if epic_name_field:
                issue_dict[epic_name_field] = summary
                
        except Exception as e:
            logger.warning(f"Could not set epic name field: {e}")
        
        return self.jira.create_issue(fields=issue_dict)
    
    def _create_task(self, summary: str, epic_key: str):
        """Create a task issue linked to an epic."""
        issue_dict = {
            'project': {'key': self.project_key},
            'summary': summary,
            'description': f'Task created by Hackathon in a Box\n\nDescription: {summary}',
            'issuetype': {'name': 'Task'},
        }
        
        # Create the task
        task_issue = self.jira.create_issue(fields=issue_dict)
        
        # Link to epic (method varies by Jira version)
        try:
            # Try to link using epic link field
            fields = self.jira.fields()
            epic_link_field = None
            
            for field in fields:
                if field['name'].lower() in ['epic link', 'epic']:
                    epic_link_field = field['id']
                    break
            
            if epic_link_field:
                task_issue.update(fields={epic_link_field: epic_key})
            else:
                # Fallback: create an issue link
                self.jira.create_issue_link(
                    type="Epic-Story Link",
                    inwardIssue=task_issue.key,
                    outwardIssue=epic_key
                )
                
        except Exception as e:
            logger.warning(f"Could not link task {task_issue.key} to epic {epic_key}: {e}")
        
        return task_issue
