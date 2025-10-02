# Testing Hackathon in a Box

Complete guide for testing the entire application from setup to full pipeline execution.

## 🚀 Quick Start Test

### 1. Environment Setup Test
```bash
# Check Python version (requires 3.8+)
python --version

# Verify virtual environment (recommended)
python -m venv venv
# Windows: venv\Scripts\activate
# Unix: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify core imports work
python -c "from app.state import HackathonState; print('✅ Core imports working')"
```

### 2. Configuration Test
```bash
# Copy environment template
copy .env.example .env  # Windows
# cp .env.example .env    # Unix

# Edit .env with your API keys:
# OPENAI_API_KEY=your_openai_key_here
# GITHUB_TOKEN=your_github_token (optional)
# JIRA_BASE_URL=your_jira_url (optional)
```

### 3. Unit Tests
```bash
# Run all unit tests
pytest tests/test_units.py -v

# Expected output: 18/18 tests passing
```

## 🧪 Component Testing

### Test Individual Tools

#### GitHub Tool (Optional)
```bash
# Test GitHub integration (requires GITHUB_TOKEN)
python -c "
from app.tools.github_tool import GitHubTool
tool = GitHubTool()
print(f'GitHub enabled: {tool.enabled}')
"
```

#### MCP Servers
```bash
# Test MCP server imports
python mcp_servers/example_usage.py

# Test GitHub MCP (requires GITHUB_TOKEN)
python mcp_servers/test_mcp.py
```

#### HTML to PNG Converter
```bash
# Test wireframe conversion
python tools/convert_html_to_png.py tools/sample_wireframe.html

# Check output
ls -la tools/sample_wireframe.png  # Unix
dir tools\sample_wireframe.png     # Windows
```

#### Document Generation
```bash
# Test PowerPoint generation
python -c "
from app.tools.docs_tool import DocsTool
tool = DocsTool()
path = tool.make_pitch_deck('Test', ['Point 1', 'Point 2'])
print(f'Slides created: {path}')
"
```

### Test Individual Agents

#### Researcher Agent
```bash
python -c "
from app.state import HackathonState
from app.agents.researcher import research_agent
state = HackathonState(challenge='Build a task management app')
result = research_agent(state)
print(f'Research generated: {len(result.research) if result.research else 0} characters')
"
```

#### Designer Agent
```bash
python -c "
from app.state import HackathonState
from app.agents.designer import designer_agent
state = HackathonState(challenge='Build a task management app', research='Users need simple task tracking')
result = designer_agent(state)
print(f'Design assets: {len(result.design_assets)}')
"
```

## 🔄 Full Pipeline Testing

### Minimal Test (No External APIs)
```bash
# Test with minimal external dependencies
python -m app.main --challenge "Build a simple calculator app" --debug
```

### Complete Test (With APIs)
```bash
# Full test with all integrations (requires API keys)
python -m app.main --challenge "Build a social media app for pet owners"
```

### Custom Test Parameters
```bash
# Test with specific model
python -m app.main --challenge "Build a weather app" --model gpt-4

# Test with custom iterations
python -m app.main --challenge "Build a notes app" --max-iterations 1
```

## 📊 Expected Outputs

### Successful Pipeline Run Should Create:

```
outputs/
├── design/
│   ├── pet-social-media-wireframe.html
│   ├── pet-social-media-wireframe.png (if playwright available)
│   └── design_notes.md
├── development/
│   └── pet-social-media/
│       ├── README.md
│       ├── app.py
│       ├── requirements.txt
│       └── other_files...
├── documentation/
│   ├── pet-social-media-specification.md
│   └── pet-social-media-pitch_deck.pptx
└── summary.json
```

### Console Output Should Show:
```
🔬 Research Agent: Analyzing market and requirements...
👨‍💻 Development Agent: Creating codebase...
🎨 Designer Agent: Creating wireframes...
📋 Product Manager: Planning project...
📑 Presenter Agent: Creating documentation...
🔍 Red Team Agent: Reviewing project...

✅ Project approved after 1 iteration
📦 Results saved to: outputs/pet-social-media-<timestamp>
```

## 🐛 Troubleshooting

### Common Issues & Solutions

#### "No module named 'app'"
```bash
# Ensure you're in the project root directory
cd hackathon_in_a_box
python -m app.main --help
```

#### "OpenAI API Error"
```bash
# Check API key
python -c "import os; print('API key set:', bool(os.getenv('OPENAI_API_KEY')))"

# Test API connection
python -c "
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model='gpt-3.5-turbo', max_tokens=10)
response = llm.invoke([{'role': 'user', 'content': 'Hi'}])
print('✅ OpenAI connection working')
"
```

#### "GitHub/Jira errors"
```bash
# These are optional - pipeline should continue without them
# Check logs for specific error messages
python -m app.main --challenge "test" --debug
```

#### "Playwright not available"
```bash
# Install Playwright for PNG conversion
pip install playwright
playwright install chromium
```

#### "Memory/Token limits"
```bash
# Use smaller model
export OPENAI_MODEL=gpt-3.5-turbo

# Reduce max iterations
python -m app.main --challenge "simple app" --max-iterations 1
```

## 🧪 Test Scenarios

### Scenario 1: Basic Functionality
```bash
# Simple test without external APIs
python -m app.main --challenge "Build a calculator"
```
**Expected**: HTML wireframes, basic code files, documentation

### Scenario 2: With GitHub Integration
```bash
# Requires GITHUB_TOKEN
python -m app.main --challenge "Build a todo app"
```
**Expected**: Repository created on GitHub + local files

### Scenario 3: Complex Project
```bash
# Full-featured application
python -m app.main --challenge "Build a social media platform with real-time chat, file sharing, and AI-powered content recommendations"
```
**Expected**: Comprehensive project with multiple files and detailed specs

### Scenario 4: Error Recovery
```bash
# Test with invalid API key
OPENAI_API_KEY=invalid python -m app.main --challenge "test"
```
**Expected**: Clear error message, graceful failure

## 📈 Performance Testing

### Speed Test
```bash
# Time a full pipeline run
time python -m app.main --challenge "Build a simple blog"
```
**Expected**: 2-5 minutes depending on API response times

### Concurrent Testing
```bash
# Test multiple runs (be mindful of API rate limits)
for i in {1..3}; do
  python -m app.main --challenge "Build app $i" &
done
wait
```

## ✅ Success Criteria

A successful test run should:
- ✅ Complete without crashing
- ✅ Generate files in `outputs/` directory
- ✅ Create functional code (syntactically valid)
- ✅ Produce readable documentation
- ✅ Generate visual wireframes
- ✅ Show iteration progress in logs
- ✅ Create summary with project details

## 🔄 Continuous Testing

### Automated Testing Setup
```bash
# Add to CI/CD pipeline
pytest tests/ -v
python -m app.main --challenge "Test project" --max-iterations 1
```

### Monitor API Usage
```bash
# Track OpenAI token usage
grep -r "total_tokens" ~/.openai/ || echo "No usage logs found"
```

## 🎯 Next Steps After Testing

1. **Customize for your use case**: Modify prompts, add new agents
2. **Scale up**: Use GPT-4 for higher quality outputs  
3. **Integrate**: Connect to your CI/CD, project management tools
4. **Extend**: Add new external integrations (Slack, Discord, etc.)

Happy testing! 🚀
