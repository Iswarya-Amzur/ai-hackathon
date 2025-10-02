#!/usr/bin/env python3
"""
    # Replace href="#..." with proper routes - handle exact patterns
    functional = re.sub(r'href="#"(?!\\w)', 'href="/"', functional)  # href="#" but not href="#word"
    functional = re.sub(r'href="#home"', 'href="/"', functional)
    functional = re.sub(r'href="#tasks?"', 'href="/tasks"', functional)
    functional = re.sub(r'href="#categories?"', 'href="/categories"', functional)
    functional = re.sub(r'href="#settings?"', 'href="/settings"', functional)
    functional = re.sub(r'href="#features?"', 'href="/features"', functional)
    functional = re.sub(r'href="#about"', 'href="/about"', functional)
    functional = re.sub(r'href="#contact"', 'href="/contact"', functional)pt to check actual wireframe conversion with real wireframe content.
"""

# Read the actual wireframe content
with open('d:/hackathon-gitclone/copilot/outputs/design/build-a-todo-list-app-with-categories-wireframe.html', 'r') as f:
    wireframe_content = f.read()

# Extract the body content like the real function does
import re
body_match = re.search(r'<body>(.*?)</body>', wireframe_content, re.DOTALL)
wireframe_body = body_match.group(1) if body_match else ""

print("=== Extracted Wireframe Body ===")
print(wireframe_body)

def _convert_wireframe_to_functional(wireframe_body: str) -> str:
    """Convert static wireframe content to functional Flask template."""
    if not wireframe_body:
        return "<div class='container'><h1>Welcome to your application</h1></div>"
    
    # Start with the wireframe body
    functional = wireframe_body
    
    # Convert navigation links to functional Flask routes
    # Use regex for more flexible matching of navigation links
    import re
    
    # Replace href="#..." with proper routes
    functional = re.sub(r'href="#tasks?"', 'href="/tasks"', functional)
    functional = re.sub(r'href="#settings?"', 'href="/settings"', functional)
    functional = re.sub(r'href="#home?"', 'href="/"', functional)
    functional = re.sub(r'href="#"(?!\w)', 'href="/"', functional)  # href="#" but not href="#word"
    functional = re.sub(r'href="#features?"', 'href="/features"', functional)
    functional = re.sub(r'href="#about?"', 'href="/about"', functional)
    functional = re.sub(r'href="#contact?"', 'href="/contact"', functional)
    functional = re.sub(r'href="#categories?"', 'href="/categories"', functional)
    
    # Convert forms to functional Flask forms
    if '<input' in functional and '<button' in functional:
        # Look for add task patterns
        if 'Add Task' in functional or 'add task' in functional.lower():
            functional = functional.replace(
                '<div class="input-area">',
                '<form action="/add_task" method="POST" class="input-area">'
            )
            functional = functional.replace(
                '<input type="text" placeholder="Add a new task...">',
                '<input type="text" name="task_title" placeholder="Add a new task..." required>'
            )
            functional = functional.replace(
                '<button>Add Task</button>',
                '<button type="submit">Add Task</button>'
            )
            # Close the form properly by replacing the next </div>
            functional = functional.replace('</div>', '</form>', 1)
    
    # Convert static task lists to dynamic ones
    if 'todo-item' in functional.lower() or 'task' in functional.lower():
        # Replace static categories and tasks with dynamic Flask template
        # Replace the category sections with dynamic content
        category_pattern = r'<div class="category">.*?</div>'
        category_replacement = '''{% for category in categories %}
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
        
        # Use re.sub to replace all category blocks
        functional = re.sub(category_pattern, category_replacement, functional, flags=re.DOTALL)
    
    # Add current page highlighting for navigation
    if 'nav' in functional and '<a href=' in functional:
        # Add active class logic
        functional = functional.replace(
            'href="/"',
            'href="/" {% if request.endpoint == "index" %}class="active"{% endif %}'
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

# Test the conversion
converted = _convert_wireframe_to_functional(wireframe_body)

print("\n=== Converted Functional Template ===")
print(converted)

# Check key conversions
checks = [
    ('href="/"' in converted, "Home link conversion"),
    ('href="/categories"' in converted, "Categories link conversion"), 
    ('href="/settings"' in converted, "Settings link conversion"),
    ('action="/add_task"' in converted, "Form action"),
    ('name="task_title"' in converted, "Input name"),
    ('method="POST"' in converted, "Form method"),
    ('{% for category in categories %}' in converted, "Dynamic categories"),
    ('{{ task.title }}' in converted, "Task title template"),
    ('class="active"' in converted, "Active navigation")
]

print("\n=== Conversion Checks ===")
all_passed = True
for passed, description in checks:
    status = "✅" if passed else "❌"
    print(f"{status} {description}")
    if not passed:
        all_passed = False

if all_passed:
    print("\n🎉 All conversion checks passed!")
else:
    print("\n❌ Some conversion checks failed!")