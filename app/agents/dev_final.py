"""
Developer agent for code generation and repository creation.
"""

import os
import json
import re
import logging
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
            "Output ONLY a JSON array of file objects with 'path' and 'content' fields.\n"
            "Wrap your JSON response in ```json fenced blocks.\n"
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
        
        human_prompt = f"Create a complete full-stack web application that implements the exact wireframe design for:\n\n{context}\n\nIMPORTANT: The final application must look exactly like the wireframe provided. Extract colors, layout, navigation, and component structure from the wireframe HTML/CSS and implement them faithfully."
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        dev_logger.info("Generating code scaffold with LLM...")
        response = llm.invoke(messages)
        
        # Parse JSON from response
        scaffold_files = _parse_scaffold_response(response.content, dev_logger)
        
        dev_logger.info(f"Generated {len(scaffold_files)} files")
        return scaffold_files
        
    except Exception as e:
        dev_logger.error(f"LLM scaffold generation failed: {e}")
        return _create_default_scaffold(state, dev_logger)


def _parse_scaffold_response(response_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Parse LLM response to extract file scaffold."""
    try:
        # Extract JSON from fenced code blocks
        json_match = re.search(r'```json\s*(.*?)\s*```', response_content, re.DOTALL)
        if not json_match:
            dev_logger.warning("No JSON fenced block found in response")
            raise ValueError("No JSON block found")
        
        json_content = json_match.group(1)
        files_data = json.loads(json_content)
        
        if not isinstance(files_data, list):
            raise ValueError("JSON is not an array")
        
        scaffold_files = []
        for file_info in files_data:
            if not isinstance(file_info, dict) or 'path' not in file_info or 'content' not in file_info:
                dev_logger.warning(f"Invalid file object: {file_info}")
                continue
            
            scaffold_files.append((file_info['path'], file_info['content']))
        
        if not scaffold_files:
            raise ValueError("No valid files found in JSON")
        
        dev_logger.info(f"Successfully parsed {len(scaffold_files)} files from LLM response")
        return scaffold_files
        
    except (json.JSONDecodeError, ValueError) as e:
        dev_logger.error(f"Failed to parse scaffold JSON: {e}")
        dev_logger.debug(f"Response content: {response_content[:500]}...")
        raise


def _create_default_scaffold(state: HackathonState, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create a challenge-specific scaffold when LLM parsing fails."""
    dev_logger.info("Creating challenge-specific scaffold as fallback")
    
    project_name = safe_name(state.challenge)
    challenge_lower = state.challenge.lower()
    
    # Try to load wireframe content even in fallback
    wireframe_content = ""
    if state.design_assets:
        try:
            wireframe_path = state.design_assets[0]
            with open(wireframe_path, 'r', encoding='utf-8') as f:
                wireframe_content = f.read()
            dev_logger.info("Loaded wireframe content for fallback scaffold")
        except Exception as e:
            dev_logger.warning(f"Could not load wireframe in fallback: {e}")
    
    # Analyze challenge to determine app type and customize accordingly
    if 'weather' in challenge_lower:
        return _create_weather_specific_scaffold(state, project_name, wireframe_content, dev_logger)
    elif any(word in challenge_lower for word in ['task', 'todo', 'productivity', 'management']):
        return _create_task_specific_scaffold(state, project_name, wireframe_content, dev_logger)
    elif any(word in challenge_lower for word in ['expense', 'budget', 'finance', 'money']):
        return _create_finance_specific_scaffold(state, project_name, wireframe_content, dev_logger)
    else:
        # Use wireframe-based scaffold if available, otherwise create appropriate generic
        return _create_wireframe_based_scaffold(state, project_name, wireframe_content, dev_logger)


def _create_repository(state: HackathonState, scaffold_files: List[Tuple[str, str]], dev_logger: logging.Logger) -> str:
    """Create GitHub repository with scaffold files."""
    try:
        github_tool = GitHubTool()
        
        # Add timestamp to avoid repository name conflicts
        import time
        timestamp = str(int(time.time()))[-6:]  # Last 6 digits of timestamp
        base_name = safe_name(state.challenge)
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


def _create_weather_specific_scaffold(state: HackathonState, project_name: str, wireframe_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create weather app specific scaffold based on wireframe."""
    dev_logger.info("Creating weather app specific scaffold")
    
    # Extract styling from wireframe if available
    wireframe_styles = ""
    wireframe_body = ""
    if wireframe_content:
        import re
        style_match = re.search(r'<style>(.*?)</style>', wireframe_content, re.DOTALL)
        if style_match:
            wireframe_styles = style_match.group(1)
        
        body_match = re.search(r'<body>(.*?)</body>', wireframe_content, re.DOTALL)
        if body_match:
            wireframe_body = body_match.group(1)
    
    readme_content = f"""# {project_name.title()}

{state.challenge}

A modern weather application with real-time forecasts and beautiful interface.

## Features

- Current weather conditions
- 7-day weather forecast
- Location-based weather data
- Responsive mobile-first design
- Clean, intuitive interface

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open your browser to http://localhost:5000

Generated by Hackathon in a Box
"""
    
    app_content = f'''"""
Weather Application - {state.challenge}
"""

from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# Mock weather data for demo - matches wireframe structure
MOCK_WEATHER_DATA = {{
    "current": {{
        "location": "City Name",
        "temperature": "25°C",
        "condition": "Sunny",
        "humidity": "45%",
        "wind": "10 km/h"
    }},
    "forecast": [
        {{"day": "Mon", "temp": "22°C", "condition": "Sunny"}},
        {{"day": "Tue", "temp": "20°C", "condition": "Cloudy"}},
        {{"day": "Wed", "temp": "18°C", "condition": "Rain"}},
        {{"day": "Thu", "temp": "21°C", "condition": "Sunny"}},
        {{"day": "Fri", "temp": "19°C", "condition": "Partly Cloudy"}},
        {{"day": "Sat", "temp": "23°C", "condition": "Sunny"}},
        {{"day": "Sun", "temp": "24°C", "condition": "Sunny"}}
    ]
}}

@app.route('/')
def index():
    return render_template('weather.html', weather=MOCK_WEATHER_DATA)

@app.route('/forecast')
def forecast():
    return render_template('weather.html', weather=MOCK_WEATHER_DATA)

@app.route('/alerts')
def alerts():
    return render_template('weather.html', weather=MOCK_WEATHER_DATA)

@app.route('/settings')
def settings():
    return render_template('weather.html', weather=MOCK_WEATHER_DATA)

@app.route('/api/weather/<city>')
def get_weather(city):
    # In a real app, integrate with weather API
    weather_data = MOCK_WEATHER_DATA.copy()
    weather_data["current"]["location"] = city
    return jsonify(weather_data)

if __name__ == '__main__':
    app.run(debug=True)
'''

    # Create weather template based on wireframe or with wireframe-inspired design
    default_styles = '''
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f4f4f4;
            color: #333;
        }
        header {
            background-color: #ffffff;
            padding: 10px;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }
        nav {
            margin: 10px 0;
        }
        nav a {
            margin: 0 15px;
            text-decoration: none;
            color: #333;
            padding: 5px 10px;
            border-radius: 3px;
        }
        nav a:hover {
            background-color: #f0f0f0;
        }
        .container {
            padding: 15px;
        }
        .weather-summary {
            background-color: #ffffff;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
            margin-bottom: 15px;
        }
        .forecast {
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
        }
        .forecast-item {
            background-color: #ffffff;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
            flex: 1 1 45%;
            margin: 5px;
            text-align: center;
            min-width: 120px;
        }
        footer {
            text-align: center;
            padding: 10px;
            background-color: #ffffff;
            margin-top: 20px;
        }
        @media (max-width: 768px) {
            .forecast-item {
                flex: 1 1 100%;
            }
        }
    '''
    
    default_body = '''
    <header>
        <h1>Weather App</h1>
        <nav>
            <a href="/">Home</a>
            <a href="/forecast">Forecast</a>
            <a href="/alerts">Alerts</a>
            <a href="/settings">Settings</a>
        </nav>
    </header>
    <div class="container">
        <div class="weather-summary">
            <h2>Current Weather</h2>
            <p>Location: {{ weather.current.location }}</p>
            <p>Temperature: {{ weather.current.temperature }}</p>
            <p>Condition: {{ weather.current.condition }}</p>
        </div>
        <h2>7-Day Forecast</h2>
        <div class="forecast">
            {% for day in weather.forecast %}
            <div class="forecast-item">
                <h3>{{ day.day }}</h3>
                <p>{{ day.temp }}</p>
                <p>{{ day.condition }}</p>
            </div>
            {% endfor %}
        </div>
    </div>
    <footer>
        <p>&copy; 2023 Weather App</p>
    </footer>
    '''

    weather_template = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Weather App</title>
    <style>
        {wireframe_styles if wireframe_styles else default_styles}
    </style>
</head>
<body>
    {wireframe_body if wireframe_body else default_body}
</body>
</html>'''

    requirements_content = """flask==2.3.3
jinja2==3.1.2
werkzeug==2.3.7
requests==2.31.0
"""
    
    return [
        ("README.md", readme_content),
        ("app.py", app_content),
        ("templates/weather.html", weather_template),
        ("requirements.txt", requirements_content)
    ]


def _create_task_specific_scaffold(state: HackathonState, project_name: str, wireframe_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create task management app specific scaffold."""
    return _create_wireframe_based_scaffold(state, project_name, wireframe_content, dev_logger)


def _create_finance_specific_scaffold(state: HackathonState, project_name: str, wireframe_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create finance/expense tracking app specific scaffold."""
    return _create_wireframe_based_scaffold(state, project_name, wireframe_content, dev_logger)


def _create_wireframe_based_scaffold(state: HackathonState, project_name: str, wireframe_content: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create scaffold based on wireframe content when available."""
    dev_logger.info("Creating wireframe-based scaffold")
    
    if wireframe_content:
        # Extract styles and structure from wireframe
        import re
        style_match = re.search(r'<style>(.*?)</style>', wireframe_content, re.DOTALL)
        wireframe_styles = style_match.group(1) if style_match else ""
        
        body_match = re.search(r'<body>(.*?)</body>', wireframe_content, re.DOTALL)
        wireframe_body = body_match.group(1) if body_match else ""
        
        # Convert wireframe to functional template
        functional_body = _convert_wireframe_to_functional(wireframe_body)
        
        readme_content = f"""# {project_name.title()}

{state.challenge}

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open your browser to http://localhost:5000

Generated by Hackathon in a Box
"""
        
        app_content = f'''"""  
{state.challenge}
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Simple data storage
DATA_FILE = 'app_data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {{"tasks": [], "items": []}}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    data = load_data()
    return render_template('index.html', tasks=data.get("tasks", []), items=data.get("items", []))

@app.route('/tasks')
def tasks():
    data = load_data()
    return render_template('index.html', tasks=data.get("tasks", []), items=data.get("items", []))

@app.route('/add_task', methods=['POST'])
def add_task():
    task_title = request.form.get('task_title')
    task_description = request.form.get('task_description', '')
    
    if task_title:
        data = load_data()
        new_task = {{
            "id": len(data.get("tasks", [])) + 1,
            "title": task_title,
            "description": task_description,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }}
        
        if "tasks" not in data:
            data["tasks"] = []
        data["tasks"].append(new_task)
        save_data(data)
        flash('Task added successfully!', 'success')
    
    return redirect(url_for('index'))

@app.route('/edit_task/<int:task_id>')
def edit_task(task_id):
    data = load_data()
    task = next((t for t in data.get("tasks", []) if t["id"] == task_id), None)
    if task:
        return render_template('index.html', tasks=data.get("tasks", []), edit_task=task)
    return redirect(url_for('index'))

@app.route('/delete_task/<int:task_id>')
def delete_task(task_id):
    data = load_data()
    data["tasks"] = [t for t in data.get("tasks", []) if t["id"] != task_id]
    save_data(data)
    flash('Task deleted successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/settings')
def settings():
    return render_template('index.html', tasks=[], show_settings=True)

@app.route('/categories')
def categories():
    data = load_data()
    # Organize tasks by categories
    categories_list = []
    task_categories = {}
    
    # Group tasks by category
    for task in data.get("tasks", []):
        category = task.get("category", "General")
        if category not in task_categories:
            task_categories[category] = []
        task_categories[category].append(task)
    
    # Convert to list format for template
    for cat_name, cat_tasks in task_categories.items():
        categories_list.append({"name": cat_name, "tasks": cat_tasks})
    
    # Add default categories if empty
    if not categories_list:
        categories_list = [
            {"name": "Work", "tasks": []},
            {"name": "Personal", "tasks": []},
            {"name": "Shopping", "tasks": []}
        ]
    
    return render_template('index.html', categories=categories_list, show_categories=True)

@app.route('/features')
def features():
    return render_template('index.html', tasks=[], show_features=True)

@app.route('/about')
def about():
    return render_template('index.html', tasks=[], show_about=True)

@app.route('/contact')
def contact():
    return render_template('index.html', tasks=[], show_contact=True)

# API endpoints for AJAX functionality
@app.route('/api/tasks', methods=['GET'])
def api_get_tasks():
    data = load_data()
    return jsonify(data.get("tasks", []))

@app.route('/api/tasks', methods=['POST'])
def api_add_task():
    task_data = request.get_json()
    if not task_data or not task_data.get('title'):
        return jsonify({{'error': 'Task title is required'}}), 400
    
    data = load_data()
    new_task = {{
        "id": len(data.get("tasks", [])) + 1,
        "title": task_data['title'],
        "description": task_data.get('description', ''),
        "completed": False,
        "created_at": datetime.now().isoformat()
    }}
    
    if "tasks" not in data:
        data["tasks"] = []
    data["tasks"].append(new_task)
    save_data(data)
    
    return jsonify(new_task), 201

if __name__ == '__main__':
    app.run(debug=True)
'''

        template_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{project_name.title()}</title>
    <style>
        {wireframe_styles}
        
        /* Additional functional styles */
        .active {{
            background-color: #007bff !important;
            color: white !important;
            font-weight: bold;
        }}
        
        .task-actions {{
            margin-top: 10px;
        }}
        
        .btn-edit, .btn-delete {{
            padding: 5px 10px;
            margin-right: 10px;
            border-radius: 3px;
            text-decoration: none;
            font-size: 12px;
        }}
        
        .btn-edit {{
            background-color: #28a745;
            color: white;
        }}
        
        .btn-delete {{
            background-color: #dc3545;
            color: white;
        }}
        
        .btn-edit:hover {{
            background-color: #218838;
        }}
        
        .btn-delete:hover {{
            background-color: #c82333;
        }}
        
        .empty-state {{
            color: #666;
            font-style: italic;
            text-align: center;
            padding: 20px;
        }}
        
        .flash-messages {{
            margin: 10px 0;
        }}
        
        .flash-message {{
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 10px;
        }}
        
        .flash-success {{
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        
        .task-title {{
            font-weight: bold;
            display: block;
            margin-bottom: 5px;
        }}
        
        .task-description {{
            color: #666;
            font-size: 14px;
            margin: 5px 0;
        }}
    </style>
</head>
<body>
    {{% with messages = get_flashed_messages(with_categories=true) %}}
        {{% if messages %}}
            <div class="flash-messages">
                {{% for category, message in messages %}}
                    <div class="flash-message flash-{{{{ category }}}}">{{{{ message }}}}</div>
                {{% endfor %}}
            </div>
        {{% endif %}}
    {{% endwith %}}
    
    {functional_body}
    
    <script>
        // Add some basic interactivity
        document.addEventListener('DOMContentLoaded', function() {{
            // Auto-hide flash messages after 3 seconds
            setTimeout(function() {{
                const flashMessages = document.querySelectorAll('.flash-message');
                flashMessages.forEach(function(msg) {{
                    msg.style.transition = 'opacity 0.5s';
                    msg.style.opacity = '0';
                    setTimeout(function() {{
                        msg.remove();
                    }}, 500);
                }});
            }}, 3000);
            
            // Form validation
            const forms = document.querySelectorAll('form');
            forms.forEach(function(form) {{
                form.addEventListener('submit', function(e) {{
                    const requiredInputs = form.querySelectorAll('input[required]');
                    let isValid = true;
                    
                    requiredInputs.forEach(function(input) {{
                        if (!input.value.trim()) {{
                            isValid = false;
                            input.style.borderColor = '#dc3545';
                        }} else {{
                            input.style.borderColor = '#ccc';
                        }}
                    }});
                    
                    if (!isValid) {{
                        e.preventDefault();
                        alert('Please fill in all required fields.');
                    }}
                }});
            }});
        }});
    </script>
</body>
</html>"""
        
        requirements_content = """flask==2.3.3
jinja2==3.1.2
werkzeug==2.3.7
"""
        
        return [
            ("README.md", readme_content),
            ("app.py", app_content),
            ("templates/index.html", template_content),
            ("requirements.txt", requirements_content)
        ]
    else:
        # Fallback to challenge-appropriate generic template (not the purple one)
        return _create_clean_generic_scaffold(state, project_name, dev_logger)


def _convert_wireframe_to_functional(wireframe_body: str) -> str:
    """Convert static wireframe content to functional Flask template."""
    if not wireframe_body:
        return "<div class='container'><h1>Welcome to your application</h1></div>"
    
    # Start with the wireframe body
    functional = wireframe_body
    
    # Convert navigation links to functional Flask routes
    # Use regex for more flexible matching of navigation links
    import re
    
    # Replace href="#..." with proper routes - handle exact patterns
    functional = re.sub(r'href="#"(?!\w)', 'href="/"', functional)  # href="#" but not href="#word"
    functional = re.sub(r'href="#home"', 'href="/"', functional)
    functional = re.sub(r'href="#tasks?"', 'href="/tasks"', functional)
    functional = re.sub(r'href="#categories?"', 'href="/categories"', functional)
    functional = re.sub(r'href="#settings?"', 'href="/settings"', functional)
    functional = re.sub(r'href="#features?"', 'href="/features"', functional)
    functional = re.sub(r'href="#about"', 'href="/about"', functional)
    functional = re.sub(r'href="#contact"', 'href="/contact"', functional)
    
    # Convert forms to functional Flask forms
    if '<input' in functional and '<button' in functional:
        # Look for add task patterns
        if 'Add Task' in functional or 'add task' in functional.lower():
            # Handle different form wrapper patterns
            if 'input-area' in functional:
                functional = functional.replace(
                    '<div class="input-area">',
                    '<form action="/add_task" method="POST" class="input-area">'
                )
            else:
                functional = functional.replace(
                    '<div class="add-task">',
                    '<form action="/add_task" method="POST" class="add-task">'
                )
            
            functional = functional.replace(
                '<input type="text" placeholder="Add a new task...">',
                '<input type="text" name="task_title" placeholder="Add a new task..." required>'
            )
            functional = functional.replace(
                '<button>Add Task</button>',
                '<button type="submit">Add Task</button>'
            )
            # Close the form properly
            if '</div>' in functional and ('add-task' in functional or 'input-area' in functional):
                # Find the closing div for add-task/input-area and replace with form closing
                functional = functional.replace('</div>', '</form>', 1)
    
    # Convert static task lists to dynamic ones
    if 'task' in functional.lower() and ('Task 1:' in functional or 'Your Tasks' in functional or 'todo-item' in functional):
        # For todo apps with categories, replace all category blocks at once
        if 'category' in functional.lower() and 'todo-item' in functional.lower():
            # Find all category blocks and replace them with dynamic template
            # Use a more specific pattern to match the entire categories section
            categories_pattern = r'(        <div class="category">.*?</div>\s*)+(?=\s*</main>|\s*<footer>|\s*$)'
            categories_replacement = '''        {% for category in categories %}
        <div class="category">
            <h3>{{ category.name }}</h3>
            {% if category.tasks %}
                {% for task in category.tasks %}
                <div class="todo-item">
                    <span class="task-title">{{ task.title }}</span>
                    {% if task.description %}
                    <p class="task-description">{{ task.description }}</p>
                    {% endif %}
                    <div class="task-actions">
                        <a href="/edit_task/{{ task.id }}" class="btn-edit">Edit</a>
                        <a href="/delete_task/{{ task.id }}" class="btn-delete" onclick="return confirm('Delete this task?')">Delete</a>
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <div class="todo-item empty-state">No tasks in {{ category.name }} yet!</div>
            {% endif %}
        </div>
        {% endfor %}'''
            
            functional = re.sub(categories_pattern, categories_replacement, functional, flags=re.DOTALL)
        
        # For simple task lists (no categories)
        elif 'task-list' in functional.lower():
            task_section_pattern = r'<div class="task-list"[^>]*>.*?</div>'
            task_replacement = '''<div class="task-list">
        <h2>Your Tasks</h2>
        {% if tasks %}
            {% for task in tasks %}
            <div class="task">
                <span class="task-title">{{ task.title }}</span>
                {% if task.description %}
                <p class="task-description">{{ task.description }}</p>
                {% endif %}
                <div class="task-actions">
                    <a href="/edit_task/{{ task.id }}" class="btn-edit">Edit</a>
                    <a href="/delete_task/{{ task.id }}" class="btn-delete" onclick="return confirm('Delete this task?')">Delete</a>
                </div>
            </div>
            {% endfor %}
        {% else %}
            <div class="task empty-state">No tasks yet. Add your first task above!</div>
        {% endif %}
    </div>'''
            
            functional = re.sub(task_section_pattern, task_replacement, functional, flags=re.DOTALL)
    
    # Convert static weather forecast to dynamic (for weather apps)
    if 'forecast' in functional.lower() and 'day' in functional.lower():
        forecast_pattern = r'<div class="forecast"[^>]*>.*?</div>'
        forecast_replacement = '''<div class="forecast">
        {% for day in weather.forecast %}
        <div class="forecast-item">
            <h3>{{ day.day }}</h3>
            <p>{{ day.temp }}</p>
            <p>{{ day.condition }}</p>
        </div>
        {% endfor %}
    </div>'''
        functional = re.sub(forecast_pattern, forecast_replacement, functional, flags=re.DOTALL)
    
    # Add current page highlighting for navigation
    if 'nav' in functional and 'href=' in functional:
        # Add active class logic with proper conditions for each route
        functional = functional.replace(
            'href="/"',
            'href="/" {% if request.endpoint == "index" %}class="active"{% endif %}'
        )
        functional = functional.replace(
            'href="/tasks"',
            'href="/tasks" {% if request.endpoint == "tasks" %}class="active"{% endif %}'
        )
        functional = functional.replace(
            'href="/categories"',
            'href="/categories" {% if request.endpoint == "categories" %}class="active"{% endif %}'
        )
        functional = functional.replace(
            'href="/settings"',
            'href="/settings" {% if request.endpoint == "settings" %}class="active"{% endif %}'
        )
    
    return functional


def _create_clean_generic_scaffold(state: HackathonState, project_name: str, dev_logger: logging.Logger) -> List[Tuple[str, str]]:
    """Create a clean, generic scaffold without the purple template."""
    dev_logger.info("Creating clean generic scaffold")
    
    readme_content = f"""# {project_name.title()}

{state.challenge}

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open your browser to http://localhost:5000

Generated by Hackathon in a Box
"""
    
    app_content = f'''"""
{state.challenge}
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
'''
    
    template_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{project_name.title()}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f8f9fa;
            color: #333;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-border: 2px solid #007bff;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        .form-control {{
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 16px;
        }}
        .btn {{
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }}
        .btn:hover {{
            background-color: #0056b3;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{project_name.title()}</h1>
            <p>A simple and effective {project_name.lower()}</p>
        </div>
        <div class="content">
            <p>Welcome to your new application!</p>
            <p>This is a functional web application built with Flask.</p>
        </div>
    </div>
</body>
</html>'''
    
    requirements_content = """flask==2.3.3
jinja2==3.1.2
werkzeug==2.3.7
"""
    
    return [
        ("README.md", readme_content),
        ("app.py", app_content),
        ("templates/index.html", template_content),
        ("requirements.txt", requirements_content)
    ]
