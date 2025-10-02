"""
Conftest.py file for shared test fixtures and utilities.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
import os
import sys

# Add the project root to Python path so we can import app modules
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


@pytest.fixture(scope="session")
def test_workspace():
    """Create a temporary workspace for all tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        workspace = Path(temp_dir) / "test_workspace"
        workspace.mkdir()
        
        # Create outputs directory
        (workspace / "outputs").mkdir()
        
        # Change to workspace for test session
        original_cwd = os.getcwd()
        os.chdir(workspace)
        
        yield workspace
        
        # Restore original directory
        os.chdir(original_cwd)


@pytest.fixture
def clean_outputs():
    """Clean outputs directory before each test."""
    outputs_dir = Path("outputs")
    if outputs_dir.exists():
        shutil.rmtree(outputs_dir)
    outputs_dir.mkdir(exist_ok=True)
    yield outputs_dir
    # Cleanup happens automatically when temp directory is removed


# Pytest configuration
def pytest_configure(config):
    """Configure pytest settings."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
