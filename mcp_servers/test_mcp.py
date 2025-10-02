#!/usr/bin/env python3
"""
Test script for MCP servers.
"""

import json
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.tools.mcp_client import GitHubMCPClient


def test_github_mcp():
    """Test GitHub MCP server functionality."""
    print("🧪 Testing GitHub MCP Server...")
    
    # Check if GITHUB_TOKEN is available
    if not os.getenv("GITHUB_TOKEN"):
        print("❌ GITHUB_TOKEN not found in environment")
        print("   Set it with: export GITHUB_TOKEN=your_token_here")
        return False
    
    try:
        with GitHubMCPClient() as github:
            print("✅ MCP client started successfully")
            
            # Test listing repos
            print("📋 Testing list_repos...")
            result = github.list_repos(limit=3)
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
                return False
            
            repos = result.get("repos", [])
            print(f"✅ Found {len(repos)} repositories")
            
            for repo in repos:
                print(f"   • {repo['name']} - {repo['url']}")
            
            print("🎉 GitHub MCP server test passed!")
            return True
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def test_manual_server():
    """Test manual server communication."""
    print("\n🔧 Manual Server Test Instructions:")
    print("1. Open a new terminal")
    print("2. Set environment: export GITHUB_TOKEN=your_token")
    print("3. Run: python mcp_servers/github_server.py")
    print("4. Type this JSON request:")
    print('   {"method": "list_repos", "params": {"limit": 2}}')
    print("5. Press Enter and observe the JSON response")
    print("6. Press Ctrl+C to stop the server")


if __name__ == "__main__":
    print("🚀 MCP Server Test Suite")
    print("=" * 40)
    
    # Test automated client
    success = test_github_mcp()
    
    # Show manual testing instructions
    test_manual_server()
    
    if success:
        print("\n✅ All tests passed! MCP servers are working correctly.")
    else:
        print("\n❌ Some tests failed. Check your configuration.")
        sys.exit(1)
