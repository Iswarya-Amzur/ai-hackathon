"""
Integration tests for agent behaviors.
"""

import pytest
from unittest.mock import Mock, patch
import tempfile
from pathlib import Path

from app.state import HackathonState
from app.agents.researcher import research_agent
from app.agents.dev import dev_agent
from app.agents.designer import designer_agent
from app.agents.pm import pm_agent
from app.agents.presenter import presenter_agent
from app.agents.redteam import redteam_agent


class TestAgentIntegration:
    """Test individual agent behaviors."""
    
    @pytest.fixture
    def mock_llm_research(self):
        """Mock LLM for research agent."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat:
            mock_instance = Mock()
            mock_instance.invoke.return_value = Mock(content="""
## Competitor Scan
- Trello: Simple kanban boards
- Asana: Team project management
- Jira: Developer-focused tracking

## User Pain Points
- Complex setup processes
- Poor mobile experience
- Limited customization
- Expensive pricing tiers

## Must-Have Features
- Drag-and-drop interface
- Real-time collaboration
- Mobile responsiveness
- Custom workflows
- Integration capabilities
""")
            mock_chat.return_value = mock_instance
            yield mock_instance
    
    @pytest.fixture
    def mock_llm_dev(self):
        """Mock LLM for dev agent."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat:
            mock_instance = Mock()
            mock_instance.invoke.return_value = Mock(content="""```json
[
  {
    "path": "README.md",
    "content": "# Task Manager\\n\\nA simple task management application.\\n\\n## Features\\n- Create tasks\\n- Update status\\n- Team collaboration"
  },
  {
    "path": "app.py",
    "content": "from fastapi import FastAPI\\nfrom pydantic import BaseModel\\n\\napp = FastAPI()\\n\\nclass Task(BaseModel):\\n    title: str\\n    status: str = 'pending'\\n\\n@app.get('/')\\ndef read_root():\\n    return {'message': 'Task Manager API'}"
  },
  {
    "path": "requirements.txt",
    "content": "fastapi>=0.68.0\\nuvicorn>=0.15.0\\npydantic>=1.8.0"
  }
]```""")
            mock_chat.return_value = mock_instance
            yield mock_instance
    
    @pytest.fixture 
    def mock_github_tool(self):
        """Mock GitHub tool."""
        with patch('app.tools.github_tool.GitHubTool') as mock_class:
            mock_instance = Mock()
            mock_instance.enabled = True
            mock_instance.create_repo_with_files.return_value = "https://github.com/test/task-manager"
            mock_class.return_value = mock_instance
            yield mock_instance
    
    def test_research_agent(self, mock_llm_research):
        """Test research agent produces expected output."""
        state = HackathonState(challenge="Build a task management app")
        
        result = research_agent(state)
        
        assert result.research is not None
        assert "competitor scan" in result.research.lower()
        assert "pain points" in result.research.lower()
        assert "features" in result.research.lower()
        
        # Should not have set other fields
        assert result.repo_url is None
        assert len(result.code_paths) == 0
    
    def test_dev_agent_success(self, mock_llm_dev, mock_github_tool):
        """Test dev agent with successful GitHub creation."""
        state = HackathonState(
            challenge="Build a task management app",
            research="Research shows need for simple task tracking"
        )
        
        result = dev_agent(state)
        
        assert result.repo_url == "https://github.com/test/task-manager"
        assert len(result.code_paths) > 0
        assert "README.md" in result.code_paths
        assert "app.py" in result.code_paths
        assert result.approvals.get("dev") is True
    
    def test_dev_agent_github_failure(self, mock_llm_dev):
        """Test dev agent handles GitHub failure gracefully."""
        with patch('app.tools.github_tool.GitHubTool') as mock_class:
            mock_instance = Mock()
            mock_instance.enabled = True
            mock_instance.create_repo_with_files.side_effect = Exception("API Error")
            mock_class.return_value = mock_instance
            
            state = HackathonState(
                challenge="Build a task management app",
                research="Research data"
            )
            
            result = dev_agent(state)
            
            assert result.repo_url is None
            assert len(result.code_paths) > 0  # Should still have local files
            assert result.approvals.get("dev") is not True
    
    def test_designer_agent(self):
        """Test designer agent creates design assets."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat:
            mock_instance = Mock()
            mock_instance.invoke.return_value = Mock(content="""<!DOCTYPE html>
<html>
<head><title>Task Manager Wireframe</title></head>
<body>
    <div class="header">
        <h1>Task Manager</h1>
        <nav>Home | Tasks | Teams</nav>
    </div>
    <div class="main">
        <div class="sidebar">
            <h3>Filters</h3>
            <ul>
                <li>All Tasks</li>
                <li>My Tasks</li>
                <li>Completed</li>
            </ul>
        </div>
        <div class="content">
            <h2>Task List</h2>
            <div class="task-item">Sample Task</div>
        </div>
    </div>
</body>
</html>""")
            mock_chat.return_value = mock_instance
            
            with tempfile.TemporaryDirectory() as temp_dir:
                import os
                original_cwd = os.getcwd()
                os.chdir(temp_dir)
                
                try:
                    state = HackathonState(
                        challenge="Build a task management app",
                        research="Research data"
                    )
                    
                    result = designer_agent(state)
                    
                    assert len(result.design_assets) > 0
                    assert any("wireframe" in asset for asset in result.design_assets)
                    assert result.design_notes is not None
                finally:
                    os.chdir(original_cwd)
    
    def test_pm_agent_with_jira(self):
        """Test PM agent with Jira integration."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat, \
             patch('app.tools.jira_tool.JiraTool') as mock_jira_class:
            
            # Mock LLM response
            mock_llm = Mock()
            mock_llm.invoke.return_value = Mock(content='{"epic": "Task Manager Development", "tasks": ["Setup project", "Create API", "Build UI", "Add tests"]}')
            mock_chat.return_value = mock_llm
            
            # Mock Jira tool
            mock_jira = Mock()
            mock_jira.enabled = True
            mock_jira.create_plan.return_value = (
                "https://test.atlassian.net/browse/EPIC-1",
                ["https://test.atlassian.net/browse/TASK-1", "https://test.atlassian.net/browse/TASK-2"]
            )
            mock_jira_class.return_value = mock_jira
            
            state = HackathonState(
                challenge="Build a task management app",
                research="Research data"
            )
            
            result = pm_agent(state)
            
            assert result.jira_epic_url == "https://test.atlassian.net/browse/EPIC-1"
            assert len(result.jira_tasks) == 2
    
    def test_presenter_agent(self):
        """Test presenter agent creates deliverables."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat, \
             patch('app.tools.docs_tool.DocsGenerator') as mock_docs_class:
            
            # Mock LLM responses
            mock_llm = Mock()
            def mock_invoke(messages):
                content = str(messages[0].content).lower()
                if "specification" in content:
                    return Mock(content="# Task Manager Spec\n\nDetailed specification...")
                else:  # pitch deck
                    return Mock(content="Solves real productivity problems\nBuilt with modern tech stack\nReady for user testing")
            
            mock_llm.invoke = mock_invoke
            mock_chat.return_value = mock_llm
            
            # Mock docs generator
            mock_docs = Mock()
            mock_docs.create_spec_md.return_value = "/path/to/specification.md"
            mock_docs.create_slides_pptx.return_value = "/path/to/pitch_deck.pptx"
            mock_docs_class.return_value = mock_docs
            
            state = HackathonState(
                challenge="Build a task management app",
                research="Research data"
            )
            
            result = presenter_agent(state)
            
            assert result.spec_md_path == "/path/to/specification.md"
            assert result.slides_path == "/path/to/pitch_deck.pptx"
            assert result.approvals.get("presenter") is True
    
    def test_redteam_agent_approve(self):
        """Test red team agent approval."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat:
            mock_instance = Mock()
            mock_instance.invoke.return_value = Mock(content="""
## RISKS
- Limited user testing

## MISSING PIECES  
- Advanced features

## ACCEPTANCE CHECKS
- Core functionality works ✓
- UI is functional ✓
- Documentation exists ✓

## RECOMMENDATIONS
- Add user feedback collection
- Plan feature expansion

This project meets hackathon standards.
APPROVE
""")
            mock_chat.return_value = mock_instance
            
            state = HackathonState(
                challenge="Build a task management app",
                research="Research data",
                repo_url="https://github.com/test/repo",
                iteration=1
            )
            
            result = redteam_agent(state)
            
            assert len(result.feedback) == 1
            assert "limited user testing" in result.feedback[0].lower()
            assert result.approvals.get("redteam") is True
    
    def test_redteam_agent_reject(self):
        """Test red team agent rejection."""
        with patch('langchain_openai.ChatOpenAI') as mock_chat:
            mock_instance = Mock()
            mock_instance.invoke.return_value = Mock(content="""
## RISKS
- Major security vulnerabilities
- No error handling

## MISSING PIECES
- Authentication system
- Data validation
- Testing suite

## RECOMMENDATIONS
- Implement security measures
- Add comprehensive testing
- Create error handling

This project needs significant work before presentation.
""")
            mock_chat.return_value = mock_instance
            
            state = HackathonState(
                challenge="Build a complex system",
                research="Research data",
                iteration=1
            )
            
            result = redteam_agent(state)
            
            assert len(result.feedback) == 1
            assert "security vulnerabilities" in result.feedback[0].lower()
            assert result.approvals.get("redteam") is not True


if __name__ == "__main__":
    pytest.main([__file__])
