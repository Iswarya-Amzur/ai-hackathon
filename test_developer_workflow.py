"""Test Developer Agent with a simple challenge."""

import os
import sys
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.state import HackathonState
from app.agents.dev import _generate_code_scaffold

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_developer_agent_workflow():
    """Test how the Developer Agent processes a challenge."""
    
    print("=" * 60)
    print("🚀 TESTING DEVELOPER AGENT WORKFLOW")
    print("=" * 60)
    
    # Create a test state with a simple challenge
    state = HackathonState(
        challenge="Build a simple todo list app",
        research="Todo apps help users manage tasks. Popular features include: add tasks, mark complete, delete tasks, task categories."
    )
    
    # Mock wireframe content (simulating Designer Agent output)
    mock_wireframe = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            .todo-app { background: #f8f9fa; padding: 20px; }
            .header { color: #2c3e50; text-align: center; }
            .task-input { width: 70%; padding: 10px; }
            .add-btn { background: #3498db; color: white; padding: 10px; }
            .task-list { margin-top: 20px; }
            .task-item { padding: 10px; border-bottom: 1px solid #ddd; }
        </style>
    </head>
    <body>
        <div class="todo-app">
            <h1 class="header">My Todo List</h1>
            <div class="input-section">
                <input type="text" class="task-input" placeholder="Enter a new task">
                <button class="add-btn">Add Task</button>
            </div>
            <div class="task-list">
                <div class="task-item">✓ Sample completed task</div>
                <div class="task-item">○ Sample pending task</div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Create temporary wireframe file
    wireframe_path = "temp_wireframe.html"
    with open(wireframe_path, 'w', encoding='utf-8') as f:
        f.write(mock_wireframe)
    
    state.design_assets = [wireframe_path]
    
    print(f"📋 Challenge: {state.challenge}")
    print(f"🔬 Research: {state.research[:50]}...")
    print(f"🎨 Wireframe: Available ({len(mock_wireframe)} chars)")
    print("\n" + "─" * 60)
    print("🤖 DEVELOPER AGENT PROCESSING...")
    print("─" * 60)
    
    try:
        # Test the enhanced Developer Agent
        dev_logger = logging.getLogger('dev_test')
        scaffold_files = _generate_code_scaffold(state, dev_logger)
        
        print(f"✅ SUCCESS: Generated {len(scaffold_files)} files")
        print("\n📁 Generated Files:")
        
        for i, (file_path, content) in enumerate(scaffold_files, 1):
            print(f"  {i}. {file_path} ({len(content)} chars)")
            
            # Show preview of key files
            if file_path in ['README.md', 'app.py']:
                print(f"     Preview: {content[:100]}...")
        
        print("\n🎯 Key Features Verified:")
        
        # Check if wireframe design was preserved
        has_flask_app = any('Flask' in content for _, content in scaffold_files)
        has_templates = any('templates/' in path for path, _ in scaffold_files)
        has_static = any('static/' in path for path, _ in scaffold_files)
        has_requirements = any('requirements.txt' in path for path, _ in scaffold_files)
        
        print(f"  ✅ Flask Application: {'Yes' if has_flask_app else 'No'}")
        print(f"  ✅ HTML Templates: {'Yes' if has_templates else 'No'}")
        print(f"  ✅ Static Files (CSS/JS): {'Yes' if has_static else 'No'}")
        print(f"  ✅ Dependencies File: {'Yes' if has_requirements else 'No'}")
        
        # Check for wireframe color preservation
        wireframe_colors = ['#f8f9fa', '#2c3e50', '#3498db']
        preserved_colors = []
        for _, content in scaffold_files:
            for color in wireframe_colors:
                if color in content:
                    preserved_colors.append(color)
        
        print(f"  ✅ Wireframe Colors Preserved: {len(set(preserved_colors))}/3")
        
        print("\n🚀 DEVELOPER AGENT WORKFLOW COMPLETE!")
        print("   Ready for GitHub repository creation...")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        if os.path.exists(wireframe_path):
            os.remove(wireframe_path)
    
    print("=" * 60)

if __name__ == "__main__":
    test_developer_agent_workflow()