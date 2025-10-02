"""
Developer agent for code generation and repository creation.
"""

import os
import json
import re
import logging
import time
from typing import List, Tuple
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..state import HackathonState
from ..tools.github_tool import GitHubTool
from ..util.io import safe_name

logger = logging.getLogger(__name__)


def run(state: HackathonState) -> HackathonState:
    """
    Execute development phase to generate code and create repository.
    
    Args:
        state: Current hackathon state with challenge and research
        
    Returns:
        Updated state with repository URL and code paths
    """
    # Setup dev-specific logging
    dev_logger = _setup_dev_logging()
    
    try:
        # Generate code scaffold using LLM
        scaffold_files = _generate_code_scaffold(state, dev_logger)
        
        # Create GitHub repository
        repo_url = _create_repository(state, scaffold_files, dev_logger)
        
        # Update state with results
        state.repo_url = repo_url
        state.code_paths = [file_info[0] for file_info in scaffold_files]
        state.approvals["dev"] = True
        
        dev_logger.info("Development phase completed successfully")
        logger.info(f"Repository created: {repo_url}")
        
        return state
        
    except Exception as e:
        dev_logger.error(f"Development agent failed: {e}")
        logger.error(f"Development agent failed: {e}")
        return state


def _setup_dev_logging() -> logging.Logger:
    """Setup dedicated logging for development agent."""
    dev_logger = logging.getLogger("dev_agent")
    
    # Create outputs directory if it doesn't exist
    os.makedirs("outputs", exist_ok=True)
    
    # Add file handler for dev.log
    if not dev_logger.handlers:
        handler = logging.FileHandler("outputs/dev.log", mode='w')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        dev_logger.addHandler(handler)
        dev_logger.setLevel(logging.INFO)
    
    return dev_logger


def _generate_code_scaffold(state: HackathonState, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Generate code scaffold using LLM."""
    try:
        model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        llm = ChatOpenAI(
            model=model_name,
            temperature=0.3,
            max_tokens=4000
        )
        
        system_prompt = (
            "You are a senior full-stack developer. Create a complete web application that EXACTLY matches the provided wireframe.\n"
            "CRITICAL REQUIREMENTS:\n"
            "1. ANALYZE the wireframe HTML/CSS structure and replicate it precisely\n"
            "2. Use Flask for backend with proper REST API endpoints\n"
            "3. Extract the EXACT layout, colors, styling, and structure from the wireframe\n"
            "4. Maintain the same navigation structure and UI components as shown\n"
            "5. Convert wireframe placeholder content to functional features\n"
            "6. Keep the same visual design and responsive behavior\n"
            "7. Add necessary JavaScript for interactivity while preserving the design\n"
            "8. Include proper form handling and data persistence\n\n"
            "WIREFRAME IMPLEMENTATION PRIORITY:\n"
            "- If wireframe is provided, the final app MUST look exactly like it\n"
            "- Use the exact same color scheme, layout, and component structure\n"
            "- Convert static wireframe elements to functional code\n"
            "- Maintain responsive design principles from wireframe\n"
            "- DO NOT use generic purple gradients or 'Welcome to Your Project' templates\n\n"
            "JSON OUTPUT REQUIREMENTS (CRITICAL):\n"
            "1. Output ONLY valid JSON - no explanatory text before or after\n"
            "2. Wrap in ```json and ``` tags\n"
            "3. Escape all quotes, newlines, and special characters properly\n"
            "4. Use double quotes for all strings, not single quotes\n"
            "5. Validate JSON syntax before responding\n"
            "6. Each file object must have exactly 'path' and 'content' fields\n\n"
            "EXACT FORMAT REQUIRED:\n"
            "```json\n"
            "[\n"
            "  {\"path\": \"README.md\", \"content\": \"escaped content here\"},\n"
            "  {\"path\": \"app.py\", \"content\": \"escaped content here\"}\n"
            "]\n"
            "```\n\n"
            "Include: README.md, main Flask app, templates/, static/, requirements.txt.\n"
            "The final application must look and function like the wireframe provided."
        )
        
        context = f"Challenge: {state.challenge}"
        if state.research:
            context += f"\n\nResearch findings: {state.research[:500]}..."
        
        # Read actual wireframe content from design_assets
        wireframe_content = ""
        if state.design_assets:
            try:
                wireframe_path = state.design_assets[0]  # First design asset is wireframe
                dev_logger.info(f"Reading wireframe from: {wireframe_path}")
                with open(wireframe_path, 'r', encoding='utf-8') as f:
                    wireframe_content = f.read()
                context += f"\n\nWIREFRAME TO IMPLEMENT:\n{wireframe_content}\n"
                dev_logger.info("Successfully loaded wireframe content for code generation")
            except Exception as e:
                dev_logger.warning(f"Could not load wireframe: {e}")
                context += "\n\nNo wireframe available - create a modern, responsive design"
        elif hasattr(state, 'wireframes') and state.wireframes:
            context += f"\n\nWireframe guidance: {state.wireframes[:300]}..."
        
        human_prompt = f"Create a complete full-stack web application that implements the exact wireframe design for:\n\n{context}\n\nIMPORTANT: The final application must look exactly like the wireframe provided. Extract colors, layout, navigation, and component structure from the wireframe HTML/CSS and implement them faithfully."
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        dev_logger.info("Generating code scaffold with LLM...")
        
        # Implement retry logic for robust JSON parsing
        max_retries = 3
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    dev_logger.info(f"Retry attempt {attempt + 1}/{max_retries}")
                    # Modify prompt for retry attempts to be more explicit about JSON
                    retry_system_prompt = system_prompt + f"""
                    
CRITICAL: This is retry attempt {attempt + 1}. The previous response had JSON formatting issues.
ENSURE PERFECT JSON SYNTAX:
- Double quotes only, no single quotes
- Properly escaped content with \\n for newlines and \\" for quotes
- No trailing commas
- Validate JSON structure before responding
"""
                    messages = [
                        SystemMessage(content=retry_system_prompt),
                        HumanMessage(content=human_prompt)
                    ]
                else:
                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=human_prompt)
                    ]
                
                response = llm.invoke(messages)
                
                # Parse JSON from response with multiple strategies
                scaffold_files = _parse_scaffold_response(response.content, dev_logger)
                
                dev_logger.info(f"Successfully generated {len(scaffold_files)} files on attempt {attempt + 1}")
                return scaffold_files
                
            except (json.JSONDecodeError, ValueError) as e:
                dev_logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    dev_logger.error(f"All {max_retries} attempts failed. Using fallback.")
                    raise e
                else:
                    dev_logger.info("Retrying with improved prompt...")
                    continue
        
    except Exception as e:
        dev_logger.error(f"LLM scaffold generation failed after all retries: {e}")
        return _create_default_scaffold(state, dev_logger)


def _parse_scaffold_response(response_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Parse LLM response to extract file scaffold with multiple strategies."""
    
    # Strategy 1: Extract from ```json code blocks
    json_content = _extract_json_from_response(response_content, dev_logger)
    if json_content:
        try:
            files_data = json.loads(json_content)
            return _validate_and_process_files(files_data, dev_logger)
        except json.JSONDecodeError as e:
            dev_logger.warning(f"Strategy 1 failed - JSON decode error: {e}")
    
    # Strategy 2: Find JSON array pattern anywhere in response
    json_content = _extract_json_array_pattern(response_content, dev_logger)
    if json_content:
        try:
            files_data = json.loads(json_content)
            return _validate_and_process_files(files_data, dev_logger)
        except json.JSONDecodeError as e:
            dev_logger.warning(f"Strategy 2 failed - JSON decode error: {e}")
    
    # Strategy 3: Try to fix common JSON issues
    json_content = _fix_common_json_issues(response_content, dev_logger)
    if json_content:
        try:
            files_data = json.loads(json_content)
            return _validate_and_process_files(files_data, dev_logger)
        except json.JSONDecodeError as e:
            dev_logger.warning(f"Strategy 3 failed - JSON decode error: {e}")
    
    # All strategies failed
    dev_logger.error("All JSON parsing strategies failed")
    dev_logger.debug(f"Response content: {response_content[:1000]}...")
    raise ValueError("Could not extract valid JSON from LLM response")


def _extract_json_from_response(response_content: str, dev_logger: logging.Logger) -> str:
    """Extract JSON from ```json code blocks."""
    json_match = re.search(r'```json\s*(.*?)\s*```', response_content, re.DOTALL)
    if json_match:
        json_content = json_match.group(1).strip()
        dev_logger.debug("Found JSON in code blocks")
        return json_content
    return None


def _extract_json_array_pattern(response_content: str, dev_logger: logging.Logger) -> str:
    """Extract JSON array pattern from anywhere in response."""
    # Look for array patterns starting with [ and ending with ]
    array_pattern = r'\[\s*\{.*?\}\s*\]'
    json_match = re.search(array_pattern, response_content, re.DOTALL)
    if json_match:
        json_content = json_match.group(0)
        dev_logger.debug("Found JSON array pattern")
        return json_content
    return None


def _fix_common_json_issues(response_content: str, dev_logger: logging.Logger) -> str:
    """Attempt to fix common JSON formatting issues."""
    # Extract potential JSON content
    json_content = None
    
    # Try to find any content that looks like JSON
    for pattern in [r'```json\s*(.*?)\s*```', r'\[\s*\{.*?\}\s*\]', r'\{.*?\}']:
        match = re.search(pattern, response_content, re.DOTALL)
        if match:
            json_content = match.group(1) if pattern.startswith('```') else match.group(0)
            break
    
    if not json_content:
        return None
    
    dev_logger.debug("Attempting to fix JSON issues")
    
    # Common fixes
    fixes_applied = []
    
    # Fix 1: Replace single quotes with double quotes (but not inside strings)
    if "'" in json_content and '"' not in json_content:
        json_content = json_content.replace("'", '"')
        fixes_applied.append("single-to-double-quotes")
    
    # Fix 2: Add missing commas between objects
    json_content = re.sub(r'}\s*{', '},{', json_content)
    
    # Fix 3: Fix unterminated strings by finding unmatched quotes
    lines = json_content.split('\n')
    fixed_lines = []
    for line in lines:
        # Count quotes in line
        quote_count = line.count('"')
        # If odd number of quotes, likely unterminated string
        if quote_count % 2 == 1 and not line.strip().endswith('",') and not line.strip().endswith('"'):
            line = line.rstrip() + '"'
            fixes_applied.append("unterminated-string")
        fixed_lines.append(line)
    json_content = '\n'.join(fixed_lines)
    
    # Fix 4: Ensure trailing comma is removed from last element
    json_content = re.sub(r',\s*]', ']', json_content)
    json_content = re.sub(r',\s*}', '}', json_content)
    
    if fixes_applied:
        dev_logger.info(f"Applied JSON fixes: {', '.join(fixes_applied)}")
    
    return json_content


def _validate_and_process_files(files_data: any, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Validate and process the parsed JSON data."""
    if not isinstance(files_data, list):
        raise ValueError("JSON is not an array")
    
    scaffold_files = []
    invalid_count = 0
    
    for i, file_info in enumerate(files_data):
        if not isinstance(file_info, dict):
            dev_logger.warning(f"File {i}: Not a dictionary object")
            invalid_count += 1
            continue
            
        if 'path' not in file_info:
            dev_logger.warning(f"File {i}: Missing 'path' field")
            invalid_count += 1
            continue
            
        if 'content' not in file_info:
            dev_logger.warning(f"File {i}: Missing 'content' field")
            invalid_count += 1
            continue
        
        # Validate path
        path = file_info['path']
        if not isinstance(path, str) or not path.strip():
            dev_logger.warning(f"File {i}: Invalid path '{path}'")
            invalid_count += 1
            continue
            
        # Validate content
        content = file_info['content']
        if not isinstance(content, str):
            dev_logger.warning(f"File {i}: Content is not a string")
            invalid_count += 1
            continue
        
        scaffold_files.append((path.strip(), content))
    
    if not scaffold_files:
        raise ValueError("No valid files found in JSON")
    
    if invalid_count > 0:
        dev_logger.warning(f"Skipped {invalid_count} invalid file objects")
    
    dev_logger.info(f"Successfully validated {len(scaffold_files)} files from JSON")
    return scaffold_files


def _create_default_scaffold(state: HackathonState, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create a safe default scaffold when LLM parsing fails."""
    dev_logger.info("Creating default full-stack scaffold as fallback")
    
    project_name = safe_name(state.challenge)
    
    readme_content = f"""# {project_name.title()}

{state.challenge}

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open your browser to http://localhost:5000

## Features

- Complete Flask web application
- Responsive web interface
- REST API endpoints
- Modern UI/UX design
- Form handling and data persistence

Generated by Hackathon in a Box
"""
    
    app_content = '''"""
Complete Flask web application scaffold.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

# Simple data storage
DATA_FILE = 'app_data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {'items': [], 'settings': {}}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def home():
    data = load_data()
    return render_template('index.html', items=data['items'])

@app.route('/dashboard')
def dashboard():
    data = load_data()
    return render_template('dashboard.html', 
                         total_items=len(data['items']),
                         recent_items=data['items'][-5:])

@app.route('/settings')
def settings():
    return render_template('settings.html')

@app.route('/api/items', methods=['GET'])
def get_items():
    data = load_data()
    return jsonify(data['items'])

@app.route('/api/items', methods=['POST'])
def add_item():
    data = load_data()
    new_item = {
        'id': len(data['items']) + 1,
        'title': request.form.get('title', ''),
        'description': request.form.get('description', ''),
        'created_at': datetime.now().isoformat()
    }
    data['items'].append(new_item)
    save_data(data)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
'''
    
    base_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Hackathon Project{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <nav class="navbar">
        <div class="nav-container">
            <div class="nav-brand">
                <a href="/">🚀 Project</a>
            </div>
            <div class="nav-links">
                <a href="/" class="{% if request.endpoint == 'home' %}active{% endif %}">Home</a>
                <a href="/dashboard" class="{% if request.endpoint == 'dashboard' %}active{% endif %}">Dashboard</a>
                <a href="/settings" class="{% if request.endpoint == 'settings' %}active{% endif %}">Settings</a>
            </div>
        </div>
    </nav>
    
    <main class="main-content">
        {% block content %}{% endblock %}
    </main>
    
    <script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>'''
    
    index_template = '''{% extends "base.html" %}

{% block content %}
<div class="container">
    <div class="hero">
        <h1>Welcome to Your Project</h1>
        <p>Start building something amazing!</p>
    </div>
    
    <div class="card">
        <h2>Add New Item</h2>
        <form action="/api/items" method="POST" class="form">
            <div class="form-group">
                <label for="title">Title</label>
                <input type="text" id="title" name="title" required>
            </div>
            <div class="form-group">
                <label for="description">Description</label>
                <textarea id="description" name="description" rows="3"></textarea>
            </div>
            <button type="submit" class="btn btn-primary">Add Item</button>
        </form>
    </div>
    
    <div class="card">
        <h2>Recent Items</h2>
        {% if items %}
            <div class="items-list">
                {% for item in items %}
                <div class="item">
                    <h3>{{ item.title }}</h3>
                    <p>{{ item.description }}</p>
                    <small>{{ item.created_at }}</small>
                </div>
                {% endfor %}
            </div>
        {% else %}
            <p class="empty-state">No items yet. Add your first item above!</p>
        {% endif %}
    </div>
</div>
{% endblock %}'''
    
    dashboard_template = '''{% extends "base.html" %}

{% block content %}
<div class="container">
    <h1>Dashboard</h1>
    
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-number">{{ total_items }}</div>
            <div class="stat-label">Total Items</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{{ recent_items|length }}</div>
            <div class="stat-label">Recent Items</div>
        </div>
    </div>
    
    <div class="card">
        <h2>Recent Activity</h2>
        {% if recent_items %}
            {% for item in recent_items %}
            <div class="activity-item">
                <strong>{{ item.title }}</strong>
                <span class="timestamp">{{ item.created_at }}</span>
            </div>
            {% endfor %}
        {% else %}
            <p class="empty-state">No recent activity</p>
        {% endif %}
    </div>
</div>
{% endblock %}'''
    
    settings_template = '''{% extends "base.html" %}

{% block content %}
<div class="container">
    <h1>Settings</h1>
    
    <div class="card">
        <h2>Application Settings</h2>
        <form class="form">
            <div class="form-group">
                <label for="app_name">Application Name</label>
                <input type="text" id="app_name" value="My Hackathon Project">
            </div>
            <div class="form-group">
                <label for="theme">Theme</label>
                <select id="theme">
                    <option value="light">Light</option>
                    <option value="dark">Dark</option>
                </select>
            </div>
            <button type="submit" class="btn btn-primary">Save Settings</button>
        </form>
    </div>
</div>
{% endblock %}'''
    
    css_content = '''/* Modern CSS Styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    color: #333;
}

.navbar {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    padding: 1rem 0;
    margin-bottom: 2rem;
}

.nav-container {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 2rem;
}

.nav-brand a {
    color: white;
    text-decoration: none;
    font-size: 1.5rem;
    font-weight: bold;
}

.nav-links {
    display: flex;
    gap: 2rem;
}

.nav-links a {
    color: white;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 25px;
    background: rgba(255, 255, 255, 0.1);
    transition: all 0.3s;
}

.nav-links a:hover,
.nav-links a.active {
    background: rgba(255, 255, 255, 0.2);
    transform: translateY(-2px);
}

.main-content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 2rem;
}

.container {
    max-width: 800px;
    margin: 0 auto;
}

.hero {
    text-align: center;
    color: white;
    margin-bottom: 3rem;
}

.hero h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.hero p {
    font-size: 1.2rem;
    opacity: 0.9;
}

.card {
    background: white;
    border-radius: 15px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
}

.form {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
}

.form-group label {
    font-weight: 600;
    color: #333;
}

.form-group input,
.form-group textarea,
.form-group select {
    padding: 0.75rem;
    border: 2px solid #e1e5e9;
    border-radius: 8px;
    font-size: 1rem;
    transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
    outline: none;
    border-color: #667eea;
}

.btn {
    padding: 0.75rem 2rem;
    border: none;
    border-radius: 25px;
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.3s;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 2rem;
}

.stat-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2rem;
    border-radius: 15px;
    text-align: center;
}

.stat-number {
    font-size: 2.5rem;
    font-weight: bold;
    margin-bottom: 0.5rem;
}

.stat-label {
    font-size: 1rem;
    opacity: 0.9;
}

.items-list {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.item,
.activity-item {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #667eea;
}

.activity-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.timestamp {
    font-size: 0.9rem;
    color: #666;
}

.empty-state {
    text-align: center;
    color: #666;
    font-style: italic;
    padding: 2rem;
}

@media (max-width: 768px) {
    .nav-container {
        flex-direction: column;
        gap: 1rem;
    }
    
    .hero h1 {
        font-size: 2rem;
    }
    
    .main-content {
        padding: 0 1rem;
    }
}'''
    
    js_content = '''// Modern JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
    
    // Add form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.style.borderColor = '#e74c3c';
                } else {
                    field.style.borderColor = '#e1e5e9';
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                alert('Please fill in all required fields.');
            }
        });
    });
    
    // Add loading states to buttons
    const buttons = document.querySelectorAll('button[type="submit"]');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            this.style.opacity = '0.7';
            this.textContent = 'Loading...';
        });
    });
});'''
    
    requirements_content = """flask==3.0.0
jinja2==3.1.2
werkzeug==3.0.1
"""
    
    return [
        ("README.md", readme_content),
        ("app.py", app_content),
        ("templates/base.html", base_template),
        ("templates/index.html", index_template),
        ("templates/dashboard.html", dashboard_template),
        ("templates/settings.html", settings_template),
        ("static/style.css", css_content),
        ("static/script.js", js_content),
        ("requirements.txt", requirements_content)
    ]


def _create_repository(state: HackathonState, scaffold_files: List[Tuple[str, str]], dev_logger: logging.Logger) -> str:
    """Create GitHub repository with scaffold files."""
    try:
        github_tool = GitHubTool()
        
        # Create unique repository name with timestamp to avoid conflicts
        base_name = safe_name(state.challenge)
        timestamp = int(time.time())
        repo_name = f"{base_name}-{timestamp}"
        repo_description = f"Hackathon project: {state.challenge}"
        
        dev_logger.info(f"Creating repository: {repo_name}")
        
        repo_url = github_tool.create_repo_with_files(
            name=repo_name,
            description=repo_description,
            files=scaffold_files
        )
        
        dev_logger.info(f"Repository created successfully: {repo_url}")
        return repo_url
        
    except Exception as e:
        dev_logger.error(f"Failed to create repository: {e}")
        raise
