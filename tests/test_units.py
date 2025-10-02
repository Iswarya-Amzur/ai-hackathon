"""
Unit tests for individual components.
"""

import pytest
import json
from unittest.mock import Mock, patch

from app.state import HackathonState
from app.util.io import safe_name, write_text

# Import tools with error handling
try:
    from app.tools.github_tool import GitHubTool
except ImportError:
    GitHubTool = None

try:
    from app.tools.jira_tool import JiraTool  
except ImportError:
    JiraTool = None

from app.tools.docs_tool import DocsTool


class TestHackathonState:
    """Test HackathonState model functionality."""
    
    def test_initial_state(self):
        """Test initial state creation."""
        state = HackathonState(challenge="Test challenge")
        assert state.challenge == "Test challenge"
        assert state.research is None
        assert state.repo_url is None
        assert len(state.code_paths) == 0
        assert state.iteration == 0
        assert len(state.approvals) == 0
        assert state.approved() is False
    
    def test_approved_with_all_approvals(self):
        """Test approved() method with all required approvals."""
        state = HackathonState(
            challenge="Test",
            approvals={
                "dev": True,
                "presenter": True,
                "redteam": True
            }
        )
        assert state.approved() is True
    
    def test_approved_missing_approvals(self):
        """Test approved() method with missing approvals."""
        state = HackathonState(
            challenge="Test",
            approvals={"dev": True}
        )
        assert state.approved() is False
    
    def test_to_json(self):
        """Test JSON serialization."""
        state = HackathonState(
            challenge="Test challenge",
            research="Test research",
            repo_url="https://github.com/test/repo"
        )
        json_str = state.json_export()
        
        import json
        data = json.loads(json_str)
        
        assert data["challenge"] == "Test challenge"
        assert data["research"] == "Test research"
        assert data["repo_url"] == "https://github.com/test/repo"


class TestUtilities:
    """Test utility functions."""
    
    def test_safe_name_basic(self):
        """Test safe_name with basic input."""
        assert safe_name("Hello World") == "hello-world"
        assert safe_name("Test-Project") == "test-project"
        assert safe_name("My App 2024") == "my-app-2024"
    
    def test_safe_name_special_chars(self):
        """Test safe_name with special characters."""
        assert safe_name("App@#$%^&*()") == "app"
        assert safe_name("Test!!! Project???") == "test-project"
        assert safe_name("   spaced   out   ") == "spaced-out"
    
    def test_safe_name_empty(self):
        """Test safe_name with empty/invalid input."""
        assert safe_name("") == "untitled"
        assert safe_name("   ") == "untitled"
        assert safe_name("@#$%") == "untitled"
    
    def test_write_text(self, tmp_path):
        """Test write_text function."""
        test_file = tmp_path / "test.txt"
        content = "Hello, World!\nThis is a test."
        
        write_text(str(test_file), content)
        
        assert test_file.exists()
        assert test_file.read_text(encoding="utf-8") == content
    
    def test_write_text_creates_directory(self, tmp_path):
        """Test write_text creates parent directories."""
        test_file = tmp_path / "subdir" / "nested" / "test.txt"
        content = "Test content"
        
        write_text(str(test_file), content)
        
        assert test_file.exists()
        assert test_file.read_text(encoding="utf-8") == content


class TestGitHubTool:
    """Test GitHubTool functionality."""
    
    @pytest.mark.skipif(GitHubTool is None, reason="GitHubTool not available")
    @patch('app.tools.github_tool.GITHUB_AVAILABLE', True)
    @patch('app.tools.github_tool.Github')
    def test_github_tool_initialization(self, mock_github):
        """Test GitHubTool initialization."""
        with patch.dict('os.environ', {'GITHUB_TOKEN': 'fake_token'}):
            tool = GitHubTool()
            assert tool.enabled is True
            mock_github.assert_called_once_with("fake_token")
    
    @pytest.mark.skipif(GitHubTool is None, reason="GitHubTool not available")
    def test_github_tool_disabled_without_token(self):
        """Test GitHubTool is disabled without token."""
        with patch.dict('os.environ', {}, clear=True):
            tool = GitHubTool()
            assert tool.enabled is False
    
    @pytest.mark.skipif(GitHubTool is None, reason="GitHubTool not available")
    @patch('app.tools.github_tool.GITHUB_AVAILABLE', True)
    @patch('app.tools.github_tool.Github')
    def test_create_repo_success(self, mock_github):
        """Test successful repository creation."""
        # Mock GitHub API
        mock_user = Mock()
        mock_repo = Mock()
        mock_repo.html_url = "https://github.com/user/test-repo"
        mock_user.create_repo.return_value = mock_repo
        mock_github_instance = Mock()
        mock_github_instance.get_user.return_value = mock_user
        mock_github.return_value = mock_github_instance
        
        with patch.dict('os.environ', {'GITHUB_TOKEN': 'fake_token'}):
            tool = GitHubTool()
            
            code_files = [
                ("README.md", "# Test"),
                ("app.py", "print('hello')")
            ]
            
            repo_url = tool.create_repo_with_files("test-repo", "Test repo", code_files)
            
            assert repo_url == "https://github.com/user/test-repo"
            mock_user.create_repo.assert_called_once()


class TestJiraTool:
    """Test JiraTool functionality."""
    
    @pytest.mark.skipif(JiraTool is None, reason="JiraTool not available")
    @patch('app.tools.jira_tool.JIRA_AVAILABLE', True)
    @patch('app.tools.jira_tool.JIRA')
    def test_jira_tool_initialization(self, mock_jira):
        """Test JiraTool initialization."""
        env_vars = {
            'JIRA_BASE_URL': 'https://test.atlassian.net',
            'JIRA_EMAIL': 'user@test.com',
            'JIRA_API_TOKEN': 'token',
            'JIRA_PROJECT_KEY': 'TEST'
        }
        with patch.dict('os.environ', env_vars):
            tool = JiraTool()
            assert tool.enabled is True
            mock_jira.assert_called_once()
    
    @pytest.mark.skipif(JiraTool is None, reason="JiraTool not available")
    def test_jira_tool_disabled_without_config(self):
        """Test JiraTool is disabled without configuration."""
        with patch.dict('os.environ', {}, clear=True):
            tool = JiraTool()
            assert tool.enabled is False
    
    @pytest.mark.skipif(JiraTool is None, reason="JiraTool not available")
    @patch('app.tools.jira_tool.JIRA_AVAILABLE', True)
    @patch('app.tools.jira_tool.JIRA')
    def test_create_plan_success(self, mock_jira):
        """Test successful plan creation."""
        # Mock JIRA API
        mock_client = Mock()
        mock_epic = Mock()
        mock_epic.key = "EPIC-1"
        mock_task = Mock()
        mock_task.key = "TASK-1"
        
        mock_client.create_issue.side_effect = [mock_epic, mock_task]
        mock_client.projects.return_value = [Mock(key="TEST")]
        mock_jira.return_value = mock_client
        
        env_vars = {
            'JIRA_BASE_URL': 'https://test.atlassian.net',
            'JIRA_EMAIL': 'user@test.com',
            'JIRA_API_TOKEN': 'token',
            'JIRA_PROJECT_KEY': 'TEST'
        }
        
        with patch.dict('os.environ', env_vars):
            tool = JiraTool()
            
            epic_url, task_urls = tool.create_plan("Test Epic", ["Test Task"])
            
            assert epic_url == "https://test.atlassian.net/browse/EPIC-1"
            assert len(task_urls) == 1
            assert task_urls[0] == "https://test.atlassian.net/browse/TASK-1"


class TestDocsTool:
    """Test DocsTool functionality."""
    
    def test_docs_tool_initialization(self):
        """Test DocsTool initialization."""
        tool = DocsTool()
        assert tool is not None
    
    def test_write_spec(self, tmp_path):
        """Test specification writing."""
        tool = DocsTool()
        # Override outputs_dir for test
        tool.outputs_dir = tmp_path
        
        spec_content = "This is a test specification."
        title = "Test Spec"
        
        spec_path = tool.write_spec(title, spec_content)
        
        assert spec_path.endswith(".md")
        # Check that some file was created in the temp directory
        md_files = list(tmp_path.glob("*.md"))
        assert len(md_files) > 0
        
        # The method prepends the title as a header
        expected_content = f"# {title}\n\n{spec_content}"
        assert md_files[0].read_text(encoding="utf-8") == expected_content
    
    def test_make_pitch_deck(self, tmp_path):
        """Test PowerPoint slides creation."""
        tool = DocsTool()
        # Override outputs_dir for test  
        tool.outputs_dir = tmp_path
        
        bullet_points = [
            "First key point",
            "Second important item", 
            "Third critical feature"
        ]
        
        slides_path = tool.make_pitch_deck("Test Presentation", bullet_points)
        
        # Should create some file (either .pptx or .txt fallback)
        assert slides_path is not None
        created_files = list(tmp_path.iterdir())
        assert len(created_files) > 0


if __name__ == "__main__":
    pytest.main([__file__])
