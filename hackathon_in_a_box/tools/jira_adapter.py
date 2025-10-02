"""
Jira integration adapter for project management and issue tracking.

Provides functionality to create projects, manage tickets, and track progress
with graceful fallbacks when Jira integration is not available.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
import json

try:
    from jira import JIRA
    JIRA_AVAILABLE = True
except ImportError:
    JIRA_AVAILABLE = False
    JIRA = None

from ..config import JiraConfig

logger = logging.getLogger(__name__)


class JiraAdapter:
    """
    Jira API adapter with fallback functionality.
    
    Provides project management, issue tracking, and sprint planning capabilities.
    Falls back to local file operations when Jira API is not available.
    """
    
    def __init__(self, config: JiraConfig):
        """
        Initialize Jira adapter.
        
        Args:
            config: Jira configuration
        """
        self.config = config
        self.client = None
        self.available = False
        
        if JIRA_AVAILABLE and all([config.url, config.username, config.token]):
            try:
                self.client = JIRA(
                    server=config.url,
                    basic_auth=(config.username, config.token)
                )
                # Test connection
                self.client.myself()
                self.available = True
                logger.info("Jira integration initialized successfully")
            except Exception as e:
                logger.warning(f"Jira integration failed: {e}")
                self.available = False
        else:
            if not JIRA_AVAILABLE:
                logger.warning("jira package not installed - Jira integration disabled")
            else:
                logger.warning("Jira credentials not complete - Jira integration disabled")
    
    def create_epic(
        self,
        project_key: str,
        summary: str,
        description: str
    ) -> Optional[str]:
        """
        Create an epic in Jira.
        
        Args:
            project_key: Jira project key
            summary: Epic summary
            description: Epic description
            
        Returns:
            Epic key if successful, None otherwise
        """
        if not self.available:
            logger.info(f"Jira not available - would create epic: {summary}")
            return None
        
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,
                'issuetype': {'name': 'Epic'},
            }
            
            # Add epic name (required for epics)
            if hasattr(self.client, 'add_epic_name'):
                issue_dict['customfield_10011'] = summary  # Epic Name field
            
            issue = self.client.create_issue(fields=issue_dict)
            logger.info(f"Created Jira epic: {issue.key}")
            return issue.key
        except Exception as e:
            logger.error(f"Failed to create Jira epic: {e}")
            return None
    
    def create_story(
        self,
        project_key: str,
        summary: str,
        description: str,
        epic_key: Optional[str] = None,
        story_points: Optional[int] = None
    ) -> Optional[str]:
        """
        Create a user story in Jira.
        
        Args:
            project_key: Jira project key
            summary: Story summary
            description: Story description
            epic_key: Optional epic to link to
            story_points: Optional story points
            
        Returns:
            Story key if successful, None otherwise
        """
        if not self.available:
            logger.info(f"Jira not available - would create story: {summary}")
            return None
        
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,
                'issuetype': {'name': 'Story'},
            }
            
            # Add epic link if provided
            if epic_key:
                issue_dict['parent'] = {'key': epic_key}
            
            # Add story points if provided
            if story_points:
                issue_dict['customfield_10016'] = story_points  # Story Points field
            
            issue = self.client.create_issue(fields=issue_dict)
            logger.info(f"Created Jira story: {issue.key}")
            return issue.key
        except Exception as e:
            logger.error(f"Failed to create Jira story: {e}")
            return None
    
    def create_task(
        self,
        project_key: str,
        summary: str,
        description: str,
        parent_key: Optional[str] = None,
        assignee: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a task in Jira.
        
        Args:
            project_key: Jira project key
            summary: Task summary
            description: Task description
            parent_key: Optional parent issue key
            assignee: Optional assignee username
            
        Returns:
            Task key if successful, None otherwise
        """
        if not self.available:
            logger.info(f"Jira not available - would create task: {summary}")
            return None
        
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,
                'issuetype': {'name': 'Task'},
            }
            
            # Add parent link if provided
            if parent_key:
                issue_dict['parent'] = {'key': parent_key}
            
            # Add assignee if provided
            if assignee:
                issue_dict['assignee'] = {'name': assignee}
            
            issue = self.client.create_issue(fields=issue_dict)
            logger.info(f"Created Jira task: {issue.key}")
            return issue.key
        except Exception as e:
            logger.error(f"Failed to create Jira task: {e}")
            return None
    
    def update_issue_status(
        self,
        issue_key: str,
        status: str
    ) -> bool:
        """
        Update the status of a Jira issue.
        
        Args:
            issue_key: Issue key
            status: New status
            
        Returns:
            True if successful, False otherwise
        """
        if not self.available:
            logger.info(f"Jira not available - would update {issue_key} to {status}")
            return False
        
        try:
            issue = self.client.issue(issue_key)
            transitions = self.client.transitions(issue)
            
            # Find the transition that moves to the desired status
            for transition in transitions:
                if transition['to']['name'].lower() == status.lower():
                    self.client.transition_issue(issue, transition['id'])
                    logger.info(f"Updated {issue_key} status to {status}")
                    return True
            
            logger.warning(f"Status '{status}' not found for issue {issue_key}")
            return False
        except Exception as e:
            logger.error(f"Failed to update issue status: {e}")
            return False
    
    def add_comment(
        self,
        issue_key: str,
        comment: str
    ) -> bool:
        """
        Add a comment to a Jira issue.
        
        Args:
            issue_key: Issue key
            comment: Comment text
            
        Returns:
            True if successful, False otherwise
        """
        if not self.available:
            logger.info(f"Jira not available - would add comment to {issue_key}")
            return False
        
        try:
            self.client.add_comment(issue_key, comment)
            logger.info(f"Added comment to {issue_key}")
            return True
        except Exception as e:
            logger.error(f"Failed to add comment: {e}")
            return False
    
    def save_fallback_data(
        self,
        output_dir: Path,
        data: Dict[str, Any]
    ) -> None:
        """
        Save Jira-related data to local files when Jira is not available.
        
        Args:
            output_dir: Output directory
            data: Data to save
        """
        jira_dir = output_dir / "jira_fallback"
        jira_dir.mkdir(exist_ok=True)
        
        # Save epics
        if "epics" in data:
            with open(jira_dir / "epics.json", "w") as f:
                json.dump(data["epics"], f, indent=2)
        
        # Save stories
        if "stories" in data:
            with open(jira_dir / "stories.json", "w") as f:
                json.dump(data["stories"], f, indent=2)
        
        # Save tasks
        if "tasks" in data:
            with open(jira_dir / "tasks.json", "w") as f:
                json.dump(data["tasks"], f, indent=2)
        
        logger.info(f"Saved Jira fallback data to {jira_dir}")
    
    def get_project_breakdown(
        self,
        project_name: str,
        requirements: List[str]
    ) -> Dict[str, Any]:
        """
        Generate a project breakdown structure for Jira.
        
        Args:
            project_name: Project name
            requirements: List of project requirements
            
        Returns:
            Project breakdown structure
        """
        breakdown = {
            "epic": {
                "summary": f"{project_name} Development",
                "description": f"Epic for developing {project_name} during hackathon"
            },
            "stories": [],
            "tasks": []
        }
        
        # Generate stories based on typical hackathon phases
        phases = [
            ("Research & Planning", "Conduct market research and define requirements"),
            ("Design & Architecture", "Create UI/UX designs and system architecture"),
            ("Core Development", "Implement core functionality and features"),
            ("Testing & Polish", "Test features and polish user experience"),
            ("Documentation", "Create documentation and deployment guides"),
            ("Presentation", "Prepare demo and presentation materials")
        ]
        
        for phase_name, phase_desc in phases:
            story = {
                "summary": f"{project_name}: {phase_name}",
                "description": phase_desc,
                "story_points": 3
            }
            breakdown["stories"].append(story)
            
            # Add tasks for each story
            if "Research" in phase_name:
                tasks = [
                    "Market analysis",
                    "Competitor research",
                    "User persona definition"
                ]
            elif "Design" in phase_name:
                tasks = [
                    "Wireframe creation",
                    "UI mockups",
                    "System architecture"
                ]
            elif "Development" in phase_name:
                tasks = [
                    "Backend API development",
                    "Frontend implementation",
                    "Database setup"
                ]
            elif "Testing" in phase_name:
                tasks = [
                    "Unit testing",
                    "Integration testing",
                    "User acceptance testing"
                ]
            elif "Documentation" in phase_name:
                tasks = [
                    "API documentation",
                    "User guide",
                    "Deployment instructions"
                ]
            else:  # Presentation
                tasks = [
                    "Demo preparation",
                    "Slide creation",
                    "Pitch practice"
                ]
            
            for task in tasks:
                breakdown["tasks"].append({
                    "summary": f"{project_name}: {task}",
                    "description": f"Complete {task.lower()} for {project_name}",
                    "parent_story": story["summary"]
                })
        
        return breakdown
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get Jira adapter status information.
        
        Returns:
            Status dictionary
        """
        return {
            "available": self.available,
            "has_credentials": all([
                self.config.url,
                self.config.username,
                self.config.token
            ]),
            "jira_installed": JIRA_AVAILABLE,
            "url": self.config.url,
            "project_key": self.config.project_key
        }
