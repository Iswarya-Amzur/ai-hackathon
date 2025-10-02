#!/usr/bin/env python3
"""
Example usage of MCP (Model Context Protocol) architecture.

This demonstrates how to use MCP servers for external integrations
while keeping the main application isolated from service dependencies.
"""

import json
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.tools.mcp_client import GitHubMCPClient, MCPClient


def example_github_operations():
    """Example GitHub operations via MCP."""
    print("🐙 GitHub MCP Example")
    print("-" * 30)
    
    # Check environment
    if not os.getenv("GITHUB_TOKEN"):
        print("⚠️  GITHUB_TOKEN not set. Using mock mode.")
        print("   To test with real GitHub, set: export GITHUB_TOKEN=your_token")
        return
    
    try:
        # Use GitHub MCP client as context manager
        with GitHubMCPClient() as github:
            print("📡 Connected to GitHub MCP server")
            
            # List existing repositories
            print("\n📋 Your repositories:")
            repos_result = github.list_repos(limit=5)
            
            if "error" in repos_result:
                print(f"❌ Error: {repos_result['error']}")
                return
            
            repos = repos_result.get("repos", [])
            for i, repo in enumerate(repos, 1):
                print(f"   {i}. {repo['name']} - {repo['url']}")
            
            # Optionally create a test repository
            create_repo = input("\n❓ Create a test repository? (y/N): ").lower().strip()
            if create_repo == 'y':
                repo_name = f"mcp-test-repo-{os.getpid()}"
                
                print(f"🔨 Creating repository: {repo_name}")
                
                # Sample files for the repository
                files = [
                    ("README.md", f"# {repo_name.title()}\n\nCreated via MCP architecture demo."),
                    ("hello.py", "print('Hello from MCP-created repo!')\n"),
                    (".gitignore", "*.pyc\n__pycache__/\n.env\n")
                ]
                
                result = github.create_repo_with_files(
                    name=repo_name,
                    description="Test repository created via MCP",
                    files=files,
                    private=True
                )
                
                if "error" in result:
                    print(f"❌ Error creating repo: {result['error']}")
                else:
                    print(f"✅ Repository created: {result['repo_url']}")
                    print(f"📁 Added {result.get('files_added', 0)} files")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def example_manual_mcp():
    """Example of manual MCP server communication."""
    print("\n🔧 Manual MCP Communication Example")
    print("-" * 40)
    
    server_script = Path(__file__).parent.parent / "mcp_servers" / "github_server.py"
    
    print(f"📄 Server script: {server_script}")
    print("\n💡 To test manually:")
    print("1. Open terminal and run:")
    print(f"   python {server_script}")
    print("\n2. Type JSON requests (one per line):")
    print('   {"method": "list_repos", "params": {"limit": 3}}')
    print('   {"method": "create_repo_with_files", "params": {"name": "test-repo", "description": "Test"}}')
    print("\n3. Observe JSON responses on stdout")
    print("4. Server logs appear on stderr")
    
    # Example of using generic MCP client
    print("\n🤖 Programmatic example:")
    print("```python")
    print("from app.tools.mcp_client import MCPClient")
    print("")
    print("client = MCPClient('mcp_servers/github_server.py')")
    print("response = client.call_method('list_repos', {'limit': 5})")
    print("print(response)")
    print("```")


def demonstrate_mcp_benefits():
    """Explain the benefits of MCP architecture."""
    print("\n🏗️  MCP Architecture Benefits")
    print("-" * 35)
    
    benefits = [
        "🔒 Security: API keys isolated to server processes",
        "🛡️  Fault tolerance: Server crashes don't affect main app",
        "⚡ Performance: Async communication via subprocess",
        "🔧 Modularity: Easy to add/remove service integrations",
        "🌐 Scalability: Servers can run on different machines",
        "🧪 Testing: Easy to mock/stub external services",
        "📝 Standardization: Consistent JSON-RPC interface",
        "🔄 Reusability: Servers can be used by multiple applications"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")
    
    print("\n📊 Communication Flow:")
    print("   App → JSON Request → MCP Server → External API")
    print("   App ← JSON Response ← MCP Server ← External API")


if __name__ == "__main__":
    print("🚀 MCP Architecture Demo")
    print("=" * 50)
    
    # GitHub operations example
    example_github_operations()
    
    # Manual communication example
    example_manual_mcp()
    
    # Explain benefits
    demonstrate_mcp_benefits()
    
    print("\n🎉 MCP Demo Complete!")
    print("🔗 Learn more: Check the README.md for full documentation")
