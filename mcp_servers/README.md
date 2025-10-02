# MCP Servers

Model Context Protocol (MCP) servers for external service integrations.

## Available Servers

### GitHub Server (`github_server.py`)
- **Purpose**: Repository creation and file management
- **Methods**: `create_repo_with_files`, `list_repos`
- **Environment**: Requires `GITHUB_TOKEN`

## Quick Test

```bash
# Test the demo
python mcp_servers/example_usage.py

# Test with real GitHub token
export GITHUB_TOKEN=your_token
python mcp_servers/test_mcp.py
```

## Usage

### 1. Direct Server Usage
```bash
# Start server
python mcp_servers/github_server.py

# Send request (paste and press Enter)
{"method": "list_repos", "params": {"limit": 3}}
```

### 2. Client Usage
```python
from app.tools.mcp_client import GitHubMCPClient

with GitHubMCPClient() as github:
    result = github.create_repo_with_files(
        name="my-project",
        description="Test repo",
        files=[("README.md", "# Hello World")]
    )
    print(result["repo_url"])
```

## Adding New Servers

1. Create `your_service_server.py` following the GitHub server pattern
2. Implement JSON-RPC request/response handling  
3. Add client wrapper in `app/tools/mcp_client.py`
4. Test with example script

## Architecture Benefits

- 🔒 **Security**: Credentials isolated to server processes
- 🛡️ **Fault Tolerance**: Server failures don't crash main app
- ⚡ **Performance**: Async subprocess communication
- 🧪 **Testing**: Easy to mock external services
- 🔄 **Reusability**: Servers work with multiple applications
