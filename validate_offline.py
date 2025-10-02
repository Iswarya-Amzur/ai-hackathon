#!/usr/bin/env python3
"""
Simplified system validation for Hackathon in a Box.
Tests core functionality without requiring OpenAI API.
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

def test_core_imports() -> Tuple[bool, str]:
    """Test if core application modules can be imported."""
    try:
        from app.state import HackathonState
        from app.agents.researcher import run
        
        # Test creating a state object
        state = HackathonState(challenge="Test challenge")
        if state.challenge == "Test challenge":
            return True, "✅ Core modules import successfully"
        else:
            return False, "❌ State object not working correctly"
    except Exception as e:
        return False, f"❌ Import error: {e}"

def test_file_structure() -> Tuple[bool, str]:
    """Test that required files and directories exist."""
    required_paths = [
        "app/",
        "app/main.py",
        "app/state.py", 
        "app/agents/",
        "tests/",
        "requirements.txt",
        ".env"
    ]
    
    missing = []
    for path in required_paths:
        if not Path(path).exists():
            missing.append(path)
    
    if not missing:
        return True, "✅ All required files present"
    else:
        return False, f"❌ Missing files: {', '.join(missing)}"

def test_unit_tests() -> Tuple[bool, str]:
    """Run unit tests if pytest is available."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_units.py", "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.getcwd()
        )
        
        if result.returncode == 0:
            passed_count = result.stdout.count(" PASSED")
            return True, f"✅ Unit tests passed ({passed_count} tests)"
        else:
            return False, f"❌ Unit tests failed"
            
    except subprocess.TimeoutExpired:
        return False, "❌ Unit tests timed out"
    except Exception as e:
        return False, f"⚠️  Could not run unit tests: {e}"

def main():
    """Run all validation tests."""
    print("🧪 Hackathon in a Box - Offline System Validation")
    print("=" * 55)
    
    tests = [
        ("Python Version", check_python_version),
        ("File Structure", test_file_structure),
        ("Dependencies", check_dependencies), 
        ("Core Imports", test_core_imports),
        ("Unit Tests", test_unit_tests)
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
    print("\n" + "=" * 55)
    print("📊 VALIDATION SUMMARY")
    print("=" * 55)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status:<8} {test_name}")
    
    print(f"\n🎯 Score: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All core tests passed! Your system structure is ready.")
        print("\n📝 Next steps:")
        print("   1. Get OpenAI API key: https://platform.openai.com/api-keys")
        print("   2. Update OPENAI_API_KEY in .env file")
        print("   3. Run: python validate_system.py (full validation)")
        print("   4. Test: python -m app.main --challenge 'Build a todo app'")
    elif passed >= total - 1:
        print("\n⚠️  Most tests passed. Core system is working!")
        print("\n📝 Next steps:")
        print("   1. Fix any failing tests above")
        print("   2. Get OpenAI API key and update .env")
    else:
        print("\n❌ Several tests failed. Fix these issues first:")
        
        if not results.get("Dependencies", False):
            print("\n💡 Install missing dependencies:")
            print("   Install core packages first, then optional ones")
        
        if not results.get("Core Imports", False):
            print("\n💡 Check Python path and module structure")
    
    return passed >= total - 1

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
