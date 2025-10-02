#!/usr/bin/env python3
"""
System validation for Hackathon in a Box.
Tests core functionality and reports any issues.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Tuple, List

def check_python_version() -> Tuple[bool, str]:
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        return True, f"✅ Python {version.major}.{version.minor}.{version.micro}"
    else:
        return False, f"❌ Python {version.major}.{version.minor} (requires 3.8+)"

def check_dependencies() -> Tuple[bool, List[str]]:
    """Check if required dependencies are available."""
    required_packages = [
        ("langchain_openai", "langchain_openai"),
        ("pydantic", "pydantic"), 
        ("python_dotenv", "dotenv")
    ]
    
    optional_packages = [
        ("github", "github"),
        ("playwright", "playwright"), 
        ("jira", "jira"),
        ("pytest", "pytest")
    ]
    
    results = []
    all_good = True
    
    for display_name, import_name in required_packages:
        try:
            __import__(import_name)
            results.append(f"✅ {display_name} (required)")
        except ImportError:
            results.append(f"❌ {display_name} (required) - MISSING")
            all_good = False
    
    for display_name, import_name in optional_packages:
        try:
            __import__(import_name)
            results.append(f"✅ {display_name} (optional)")
        except ImportError:
            results.append(f"⚠️  {display_name} (optional) - not available")
    
    return all_good, results

def check_environment() -> Tuple[bool, List[str]]:
    """Check environment configuration."""
    results = []
    
    # Check for .env file
    env_file = Path(".env")
    if env_file.exists():
        results.append("✅ .env file found")
    else:
        results.append("⚠️  .env file not found (copy from .env.example)")
    
    # Load .env file if it exists
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except:
        pass
    
    # Check OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and len(api_key) > 10:
        results.append("✅ OPENAI_API_KEY configured")
        env_ok = True
    else:
        results.append("❌ OPENAI_API_KEY not set - REQUIRED")
        env_ok = False
    
    # Check optional tokens
    github_token = os.getenv("GITHUB_TOKEN")
    if github_token and len(github_token) > 10:
        results.append("✅ GITHUB_TOKEN configured")
    else:
        results.append("⚠️  GITHUB_TOKEN not set (optional)")
    
    return env_ok, results

def test_core_imports() -> Tuple[bool, str]:
    """Test if core application modules can be imported."""
    try:
        from app.state import HackathonState
        from app.agents.researcher import run
        return True, "✅ Core modules import successfully"
    except Exception as e:
        return False, f"❌ Import error: {e}"

def test_openai_connection() -> Tuple[bool, str]:
    """Test OpenAI API connection."""
    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage
        
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            max_tokens=10,
            temperature=0
        )
        
        response = llm.invoke([HumanMessage(content="Hi")])
        if response and hasattr(response, 'content'):
            return True, "✅ OpenAI API connection working"
        else:
            return False, "❌ OpenAI API returned unexpected response"
            
    except Exception as e:
        return False, f"❌ OpenAI API error: {str(e)[:100]}..."

def test_unit_tests() -> Tuple[bool, str]:
    """Run unit tests if pytest is available."""
    try:
        result = subprocess.run(
            ["python", "-m", "pytest", "tests/test_units.py", "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            return True, "✅ Unit tests passed"
        else:
            return False, f"❌ Unit tests failed: {result.stderr[:100]}..."
            
    except subprocess.TimeoutExpired:
        return False, "❌ Unit tests timed out"
    except Exception as e:
        return False, f"❌ Could not run unit tests: {e}"

def test_minimal_pipeline() -> Tuple[bool, str]:
    """Test a minimal pipeline run."""
    try:
        from app.state import HackathonState
        from app.agents.researcher import run
        
        # Test researcher agent only (fastest)
        state = HackathonState(challenge="Build a simple calculator app")
        result = run(state)
        
        if result.research and len(result.research) > 50:
            return True, f"✅ Minimal pipeline test passed ({len(result.research)} chars research)"
        else:
            return False, "❌ Minimal pipeline test failed - no research generated"
            
    except Exception as e:
        return False, f"❌ Minimal pipeline error: {str(e)[:100]}..."

def test_file_structure() -> Tuple[bool, str]:
    """Test that required files and directories exist."""
    required_paths = [
        "app/",
        "app/main.py",
        "app/state.py", 
        "app/agents/",
        "tests/",
        "requirements.txt",
        ".env.example"
    ]
    
    missing = []
    for path in required_paths:
        if not Path(path).exists():
            missing.append(path)
    
    if not missing:
        return True, "✅ All required files present"
    else:
        return False, f"❌ Missing files: {', '.join(missing)}"

def main():
    """Run all validation tests."""
    print("🧪 Hackathon in a Box - System Validation")
    print("=" * 50)
    
    tests = [
        ("Python Version", check_python_version),
        ("File Structure", test_file_structure),
        ("Dependencies", check_dependencies), 
        ("Environment", check_environment),
        ("Core Imports", test_core_imports),
        ("Unit Tests", test_unit_tests),
        ("OpenAI Connection", test_openai_connection),
        ("Minimal Pipeline", test_minimal_pipeline)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        try:
            success, message = test_func()
            results[test_name] = success
            
            if isinstance(message, list):
                for msg in message:
                    print(f"   {msg}")
            else:
                print(f"   {message}")
                
        except Exception as e:
            results[test_name] = False
            print(f"   ❌ Test failed with exception: {e}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 VALIDATION SUMMARY")
    print("=" * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status:<8} {test_name}")
    
    print(f"\n🎯 Score: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your system is ready to run Hackathon in a Box.")
        print("\n🚀 Try these commands:")
        print("   python -m app.main --challenge 'Build a todo app'")
        print("   python -m app.main --challenge 'Build a weather app' --model gpt-4")
    elif passed >= total - 2:
        print("\n⚠️  Most tests passed. You can likely run the application with some limitations.")
        print("\n🚀 Try a simple test:")
        print("   python -m app.main --challenge 'Build a calculator' --max-iterations 1")
    else:
        print("\n❌ Several tests failed. Fix these issues before running the full pipeline.")
        
        if not results.get("OpenAI Connection", False):
            print("\n💡 Setup OpenAI API key:")
            print("   1. Get API key from: https://platform.openai.com/api-keys")
            print("   2. Copy .env.example to .env")
            print("   3. Add: OPENAI_API_KEY=your_key_here")
        
        if not results.get("Dependencies", False):
            print("\n💡 Install missing dependencies:")
            print("   pip install -r requirements.txt")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
