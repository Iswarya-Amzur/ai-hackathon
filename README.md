# Hackathon in a Box

AI-powered hackathon project generator using LangGraph to orchestrate specialized agents.

## Overview

Automatically generates complete hackathon projects from a challenge description using 6 specialized AI agents:
- Researcher: Market analysis and requirements
- Product Manager: Feature planning and roadmap
- Designer: UI/UX wireframes and mockups
- Developer: Code architecture and implementation
- Presenter: Pitch decks and demo materials
- Quality Assurance: Testing and validation

## Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd hackathon_in_a_box

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
```

### Configuration

Edit `.env` with your API keys:
```bash
OPENAI_API_KEY=your_openai_key_here
GITHUB_TOKEN=your_github_token
# ... other optional keys
```

### MCP Servers (Optional)

For enhanced GitHub integration, you can run the Model Context Protocol (MCP) server locally:

#### Setup MCP Server
```bash
# Set environment variables
export GITHUB_TOKEN=your_github_token_here

# Test the GitHub MCP server
python mcp_servers/github_server.py
```

The server reads JSON-RPC requests from stdin and responds via stdout:

```bash
# Example request (paste into terminal)
{"method": "list_repos", "params": {"limit": 5}}

# Example response
{"result": {"repos": [{"name": "repo1", "url": "https://github.com/user/repo1", ...}]}}
```

#### Using MCP Client
```python
from app.tools.mcp_client import GitHubMCPClient

# Use as context manager
with GitHubMCPClient() as github:
    result = github.create_repo_with_files(
        name="my-hackathon-project",
        description="Generated via MCP",
        files=[("README.md", "# My Project")]
    )
    print(result["repo_url"])
```

### Run

```bash
python -m app.main --challenge "Build a social media app for pet owners"
```

Results will be generated in the `outputs/` directory.

## MCP Architecture

This project includes Model Context Protocol (MCP) servers for enhanced external integrations:

### Available MCP Servers

#### GitHub Server (`mcp_servers/github_server.py`)
- **Purpose**: Repository creation and file management
- **Protocol**: JSON-RPC via stdin/stdout
- **Methods**:
  - `create_repo_with_files`: Create repo with initial files
  - `list_repos`: List user repositories
- **Environment**: Requires `GITHUB_TOKEN`

### MCP Communication Flow

```
Client Process          MCP Server Process
     |                         |
     |--- JSON Request ------->|
     |                         |--- GitHub API
     |<-- JSON Response -------|
```

### Example MCP Usage

```bash
# Start GitHub MCP server manually
export GITHUB_TOKEN=your_token
python mcp_servers/github_server.py

# Send request (in another terminal)
echo '{"method": "list_repos", "params": {"limit": 3}}' | python mcp_servers/github_server.py
```

### Adding New MCP Servers

1. Create `mcp_servers/your_service_server.py`
2. Implement JSON-RPC request/response handling
3. Add client wrapper in `app/tools/mcp_client.py`
4. Update documentation

The MCP architecture provides:
- ✅ **Process isolation** between core app and external services
- ✅ **Standardized communication** via JSON-RPC
- ✅ **Fault tolerance** - server crashes don't affect main application
- ✅ **Scalability** - servers can run on different machines
- ✅ **Security** - credentials isolated to server processes
