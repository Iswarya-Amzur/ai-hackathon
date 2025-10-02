#!/usr/bin/env python3
"""
Test script to verify wireframe-to-functional conversion works correctly.
"""

import sys
import os

# Add the copilot app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from agents.dev import DeveloperAgent
from state import HackathonState

def test_wireframe_conversion():
    """Test the wireframe conversion functionality."""
    
    # Sample wireframe content similar to what our designer generates
    sample_wireframe = '''<div class="container">
    <header>
        <nav>
            <a href="#">Home</a>
            <a href="#tasks">Tasks</a>
            <a href="#settings">Settings</a>
        </nav>
    </header>
    
    <main>
        <h1>Task Management App</h1>
        
        <div class="add-task">
            <input type="text" placeholder="Add a new task...">
            <button>Add Task</button>
        </div>
        
        <div class="task-list">
            <h2>Your Tasks</h2>
            <div class="task">Task 1: Complete project</div>
            <div class="task">Task 2: Review code</div>
        </div>
    </main>
</div>'''

    # Create a mock state
    state = HackathonState(
        challenge="build a task management app",
        design_assets={
            "wireframes": [
                {
                    "page": "main",
                    "html_content": sample_wireframe,
                    "css_styles": "body { font-family: Arial; } .container { max-width: 800px; margin: 0 auto; }"
                }
            ]
        }
    )
    
    # Create developer agent instance
    dev_agent = DeveloperAgent()
    
    # Test the private conversion method
    from agents.dev import DeveloperAgent
    converted = dev_agent._convert_wireframe_to_functional(sample_wireframe)
    
    print("=== Original Wireframe ===")
    print(sample_wireframe)
    print("\n=== Converted Functional HTML ===")
    print(converted)
    
    # Check if conversion worked
    assert '<a href="/">Home</a>' in converted, "Home link not converted properly"
    assert '<a href="/tasks">Tasks</a>' in converted, "Tasks link not converted properly"
    assert '<a href="/settings">Settings</a>' in converted, "Settings link not converted properly"
    assert 'action="/add_task"' in converted, "Form action not added"
    assert 'name="task_title"' in converted, "Input name not added"
    assert 'method="POST"' in converted, "Form method not added"
    
    print("\n✅ All conversion checks passed!")
    
    # Test full code generation
    print("\n=== Testing Full Code Generation ===")
    try:
        result = dev_agent.develop_application(state)
        print(f"✅ Code generation completed: {result.success}")
        if result.deliverables:
            print(f"Generated {len(result.deliverables)} files")
            for filename in result.deliverables.keys():
                print(f"  - {filename}")
    except Exception as e:
        print(f"❌ Code generation failed: {e}")
    
    return True

if __name__ == "__main__":
    print("Testing Wireframe-to-Functional Conversion...")
    test_wireframe_conversion()
    print("\n🎉 Test completed!")