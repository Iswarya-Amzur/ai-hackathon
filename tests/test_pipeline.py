"""
Test suite for Hackathon in a Box pipeline.
"""

import pytest
from unittest.mock import Mock, patch
import tempfile
import os
from pathlib import Path

from app.state import HackathonState
from app.graph import build_graph, MAX_ITERS


class MockLLMResponse:
    """Mock LLM response object."""
    def __init__(self, content: str):
        self.content = content


@pytest.fixture
def temp_outputs_dir():
    """Create temporary outputs directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        outputs_dir = Path(temp_dir) / "outputs"
        outputs_dir.mkdir(exist_ok=True)
        
        # Change to temp directory for test
        original_cwd = os.getcwd()
        os.chdir(temp_dir)
        
        yield outputs_dir
        
        # Restore original directory
        os.chdir(original_cwd)


@pytest.fixture
def mock_llm():
    """Mock ChatOpenAI to return deterministic responses."""
    def mock_invoke(messages):
        # Determine response based on system prompt content
        system_content = str(messages[0].content).lower()
        
        if "researcher" in system_content or "competitor scan" in system_content:
            return MockLLMResponse("""
## Competitor Scan
Existing solutions include basic task managers and project tools.

## User Pain Points
• Lack of integrated project workflow
• Poor collaboration features
• Complex setup processes

## Must-Have Features
• Simple project creation
• Team collaboration
• Task tracking
• Progress visualization
• Mobile accessibility
""")
        
        elif "senior engineer" in system_content or "json" in system_content:
            return MockLLMResponse("""```json
[
  {"path": "README.md", "content": "# Test Project\\n\\nA simple test application."},
  {"path": "app.py", "content": "from fastapi import FastAPI\\n\\napp = FastAPI()\\n\\n@app.get('/')\\ndef home():\\n    return {'message': 'Hello World'}"},
  {"path": "requirements.txt", "content": "fastapi\\nuvicorn"}
]```""")
        
        elif "ux designer" in system_content or "wireframe" in system_content:
            return MockLLMResponse("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Wireframe</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .container { max-width: 800px; margin: 0 auto; }
        .header { background: #f0f0f0; padding: 20px; }
        .content { padding: 20px; border: 1px solid #ddd; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Test Application</h1>
        </div>
        <div class="content">
            <p>Main content area for the application.</p>
        </div>
    </div>
</body>
</html>""")
        
        elif "product manager" in system_content and "json" in system_content:
            return MockLLMResponse('{"epic": "Test Project Epic", "tasks": ["Setup environment", "Implement core features", "Add testing", "Create documentation"]}')
        
        elif "product manager" in system_content or "specification" in system_content:
            return MockLLMResponse("""
## Problem Statement
Users need a simple solution for project management.

## Target Users
Small teams and individual developers.

## Goals & Success Metrics
- Reduce project setup time by 50%
- Increase team collaboration

## Key User Flows
1. Create new project
2. Add team members
3. Track progress

## MVP Scope
- Basic project creation
- Simple task management
- Progress tracking

## Risks & Mitigation
- Technical complexity: Start with MVP
- User adoption: Focus on simplicity
""")
        
        elif "pitch deck" in system_content or "bullet" in system_content:
            return MockLLMResponse("""Solves real project management pain points
Built with modern technology stack
Clear market opportunity in team tools
Simple and intuitive user experience
Ready for immediate user feedback""")
        
        elif "critical reviewer" in system_content or "red team" in system_content:
            return MockLLMResponse("""
## RISKS
- Limited user testing
- Basic feature set

## MISSING PIECES
- User authentication
- Advanced features

## ACCEPTANCE CHECKS
- Core functionality works
- Basic UI is functional
- Documentation exists

## RECOMMENDATIONS
- Add user testing
- Expand feature set

APPROVE
""")
        
        else:
            return MockLLMResponse("Generic test response")
    
    with patch('langchain_openai.ChatOpenAI') as mock_chat:
        mock_instance = Mock()
        mock_instance.invoke = mock_invoke
        mock_chat.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def mock_github_tool():
    """Mock GitHubTool to avoid external API calls."""
    with patch('app.tools.github_tool.GitHubTool') as mock_class:
        mock_instance = Mock()
        mock_instance.create_repo_with_files.return_value = "https://github.com/test/test-repo"
        mock_class.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def mock_jira_tool():
    """Mock JiraTool to avoid external API calls."""
    with patch('app.tools.jira_tool.JiraTool') as mock_class:
        mock_instance = Mock()
        mock_instance.enabled = True
        mock_instance.create_plan.return_value = (
            "https://test.atlassian.net/browse/EPIC-1",
            ["https://test.atlassian.net/browse/TASK-1", "https://test.atlassian.net/browse/TASK-2"]
        )
        mock_class.return_value = mock_instance
        yield mock_instance


def test_full_pipeline_success(temp_outputs_dir, mock_llm, mock_github_tool, mock_jira_tool):
    """Test that the full pipeline creates all expected deliverables."""
    # Create initial state
    initial_state = HackathonState(challenge="Build a simple task management app")
    
    # Build and run graph
    graph = build_graph()
    final_state = graph.invoke(initial_state)
    
    # Assert basic state updates
    assert final_state.research is not None
    assert "competitor scan" in final_state.research.lower()
    
    # Assert development deliverables
    assert final_state.repo_url == "https://github.com/test/test-repo"
    assert len(final_state.code_paths) > 0
    assert "README.md" in final_state.code_paths
    assert final_state.approvals.get("dev") is True
    
    # Assert design deliverables
    assert len(final_state.design_assets) > 0
    assert any("wireframe" in asset for asset in final_state.design_assets)
    assert final_state.design_notes is not None
    
    # Assert PM deliverables
    assert final_state.jira_epic_url == "https://test.atlassian.net/browse/EPIC-1"
    assert len(final_state.jira_tasks) > 0
    
    # Assert presentation deliverables
    assert final_state.spec_md_path is not None
    assert final_state.slides_path is not None
    assert final_state.approvals.get("presenter") is True
    
    # Assert red team review
    assert len(final_state.feedback) > 0
    assert final_state.iteration > 0
    assert final_state.approvals.get("redteam") is True
    
    # Assert final approval
    assert final_state.approved() is True


def test_redteam_max_iterations(temp_outputs_dir, mock_llm, mock_github_tool, mock_jira_tool):
    """Test that the pipeline stops after MAX_ITERS even without approval."""
    
    # Mock red team to never approve
    def mock_invoke_no_approve(messages):
        system_content = str(messages[0].content).lower()
        
        if "critical reviewer" in system_content:
            return MockLLMResponse("""
## RISKS
- Major security vulnerabilities
- Incomplete implementation

## MISSING PIECES
- Critical features missing
- No testing

## RECOMMENDATIONS
- Complete rewrite needed
- Add comprehensive testing

This project is not ready for presentation.
""")
        else:
            # Use default mock for other agents
            return mock_llm.invoke(messages)
    
    with patch.object(mock_llm, 'invoke', side_effect=mock_invoke_no_approve):
        initial_state = HackathonState(challenge="Build a complex enterprise system")
        
        graph = build_graph()
        final_state = graph.invoke(initial_state)
        
        # Should have run exactly MAX_ITERS iterations
        assert final_state.iteration == MAX_ITERS
        
        # Should have feedback from each iteration
        assert len(final_state.feedback) == MAX_ITERS
        
        # Red team should not have approved
        assert final_state.approvals.get("redteam") is not True
        
        # Overall approval should be False
        assert final_state.approved() is False


def test_github_tool_fallback(temp_outputs_dir, mock_llm, mock_jira_tool):
    """Test behavior when GitHub tool fails."""
    
    # Mock GitHub tool to raise exception
    with patch('app.tools.github_tool.GitHubTool') as mock_class:
        mock_instance = Mock()
        mock_instance.create_repo_with_files.side_effect = Exception("GitHub API failed")
        mock_class.return_value = mock_instance
        
        initial_state = HackathonState(challenge="Test project with GitHub failure")
        
        graph = build_graph()
        final_state = graph.invoke(initial_state)
        
        # Should handle error gracefully
        assert final_state.repo_url is None
        assert final_state.approvals.get("dev") is not True


def test_jira_tool_disabled(temp_outputs_dir, mock_llm, mock_github_tool):
    """Test behavior when Jira tool is disabled."""
    
    # Mock Jira tool as disabled
    with patch('app.tools.jira_tool.JiraTool') as mock_class:
        mock_instance = Mock()
        mock_instance.enabled = False
        mock_instance.create_plan.return_value = (None, ["Task 1", "Task 2", "Task 3"])
        mock_class.return_value = mock_instance
        
        initial_state = HackathonState(challenge="Test project with Jira disabled")
        
        graph = build_graph()
        final_state = graph.invoke(initial_state)
        
        # Should handle disabled Jira gracefully
        assert final_state.jira_epic_url is None
        assert len(final_state.jira_tasks) > 0  # Should have fallback tasks
        assert all(isinstance(task, str) for task in final_state.jira_tasks)


def test_llm_parsing_fallbacks(temp_outputs_dir, mock_github_tool, mock_jira_tool):
    """Test that agents handle malformed LLM responses gracefully."""
    
    def mock_invoke_malformed(messages):
        # Return malformed responses that should trigger fallbacks
        return MockLLMResponse("This is not valid JSON or HTML")
    
    with patch('langchain_openai.ChatOpenAI') as mock_chat:
        mock_instance = Mock()
        mock_instance.invoke = mock_invoke_malformed
        mock_chat.return_value = mock_instance
        
        initial_state = HackathonState(challenge="Test malformed responses")
        
        graph = build_graph()
        final_state = graph.invoke(initial_state)
        
        # Should have research (even if malformed)
        assert final_state.research is not None
        
        # Should have fallback code files
        assert final_state.repo_url == "https://github.com/test/test-repo"
        assert len(final_state.code_paths) > 0
        
        # Should have some design assets (even fallback)
        assert len(final_state.design_assets) > 0
        
        # Should complete the pipeline despite malformed responses
        assert final_state.iteration > 0


if __name__ == "__main__":
    pytest.main([__file__])
