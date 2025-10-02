"""Test JSON parsing enhancements across agents."""

import logging
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from app.agents.dev import _parse_scaffold_response, _extract_json_from_response
from app.agents.pm import _parse_plan_response, _extract_json_from_pm_response

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def test_dev_json_parsing():
    """Test dev agent JSON parsing with various inputs."""
    print("\n=== Testing Dev Agent JSON Parsing ===")
    
    # Create a test logger
    test_logger = logging.getLogger('test_dev')
    
    # Test case 1: Clean JSON
    clean_json = '''{"files": [{"path": "app.py", "content": "print('hello')"}]}'''
    result = _parse_scaffold_response(clean_json, test_logger)
    print(f"Clean JSON: {'✓ PASS' if result else '✗ FAIL'}")
    
    # Test case 2: JSON with markdown
    markdown_json = '''```json
    {"files": [{"path": "main.py", "content": "# Main file"}]}
    ```'''
    result = _parse_scaffold_response(markdown_json, test_logger)
    print(f"Markdown JSON: {'✓ PASS' if result else '✗ FAIL'}")
    
    # Test case 3: Malformed JSON (should use fallback)
    malformed_json = '''{"files": [{"path": "test.py", "content": "print(\\"hello\\")"}]}'''
    result = _parse_scaffold_response(malformed_json, test_logger)
    print(f"Malformed JSON: {'✓ PASS' if result else '✗ FAIL'}")
    
    # Test case 4: JSON with extra text
    text_with_json = '''Here's the code structure:
    {"files": [{"path": "app.py", "content": "from flask import Flask"}]}
    This should work fine.'''
    result = _parse_scaffold_response(text_with_json, test_logger)
    print(f"Text with JSON: {'✓ PASS' if result else '✗ FAIL'}")

def test_pm_json_parsing():
    """Test PM agent JSON parsing with various inputs."""
    print("\n=== Testing PM Agent JSON Parsing ===")
    
    # Test case 1: Clean JSON
    clean_json = '''{"epic": "Build Weather App", "tasks": ["Setup", "Code", "Test"]}'''
    result = _parse_plan_response(clean_json)
    print(f"Clean JSON: {'✓ PASS' if result and result[0] and result[1] else '✗ FAIL'}")
    
    # Test case 2: JSON with markdown
    markdown_json = '''```json
    {"epic": "Todo App", "tasks": ["Init project", "Build UI", "Deploy"]}
    ```'''
    result = _parse_plan_response(markdown_json)
    print(f"Markdown JSON: {'✓ PASS' if result and result[0] and result[1] else '✗ FAIL'}")
    
    # Test case 3: Single quotes (should be fixed)
    single_quotes = """{'epic': 'Music Player', 'tasks': ['Setup Flask', 'Add audio']}"""
    result = _parse_plan_response(single_quotes)
    print(f"Single quotes: {'✓ PASS' if result and result[0] and result[1] else '✗ FAIL'}")

if __name__ == "__main__":
    print("Testing Enhanced JSON Parsing")
    print("=" * 40)
    
    test_dev_json_parsing()
    test_pm_json_parsing()
    
    print("\n" + "=" * 40)
    print("JSON Parsing Enhancement Tests Complete")