"""
Test Suite - Verify Everything Works After Cleanup
Tests all core functionality to ensure nothing broke
"""
import os
import sys
import json
from pathlib import Path

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def log(message, status="INFO"):
    """Print formatted log message"""
    icons = {
        "INFO": "[TEST]",
        "OK": "[✓ PASS]",
        "FAIL": "[✗ FAIL]",
        "WARN": "[! WARN]"
    }
    print(f"{icons.get(status, '[TEST]')} {message}")

def test_imports():
    """Test that all core modules can be imported"""
    log("Testing core module imports...", "INFO")
    
    try:
        # Core src modules
        from src import ai_agents
        log("ai_agents imported", "OK")
        
        from src import supervisor_agent
        log("supervisor_agent imported", "OK")
        
        from src import edge_tts_service
        log("edge_tts_service imported", "OK")
        
        from src import voice_generator_free
        log("voice_generator_free imported", "OK")
        
        from src import youtube_uploader
        log("youtube_uploader imported", "OK")
        
        from src import manim_renderer
        log("manim_renderer imported", "OK")
        
        from src import orchestrator
        log("orchestrator imported", "OK")
        
        from src import problem_generator
        log("problem_generator imported", "OK")
        
        from src import quality_validator
        log("quality_validator imported", "OK")
        
        from src import script_builder
        log("script_builder imported", "OK")
        
        return True
    except Exception as e:
        log(f"Import failed: {e}", "FAIL")
        return False

def test_data_files():
    """Test that data files exist and are readable"""
    log("\nTesting data files...", "INFO")
    
    success = True
    
    # Check problems.json
    problems_path = Path("data/problems.json")
    if problems_path.exists():
        try:
            with open(problems_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Handle both list and dict formats
                if isinstance(data, list):
                    problem_count = len(data)
                else:
                    problem_count = len(data.get('problems', []))
                log(f"problems.json: {problem_count} problems found", "OK")
        except Exception as e:
            log(f"problems.json: Failed to read - {e}", "FAIL")
            success = False
    else:
        log("problems.json: File not found", "FAIL")
        success = False
    
    # Check used_problems.json
    used_path = Path("data/used_problems.json")
    if used_path.exists():
        try:
            with open(used_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                log(f"used_problems.json: {len(data.get('used_ids', []))} used problems", "OK")
        except Exception as e:
            log(f"used_problems.json: Failed to read - {e}", "FAIL")
            success = False
    else:
        log("used_problems.json: File not found", "FAIL")
        success = False
    
    return success

def test_config():
    """Test configuration"""
    log("\nTesting configuration...", "INFO")
    
    # Check .env.example exists
    env_example = Path(".env.example")
    if env_example.exists():
        log(".env.example exists", "OK")
    else:
        log(".env.example not found", "WARN")
    
    # Check .env exists
    env_file = Path(".env")
    if env_file.exists():
        log(".env exists (API keys configured)", "OK")
    else:
        log(".env not found (need to configure API keys)", "WARN")
    
    # Check config/settings.py
    settings_path = Path("config/settings.py")
    if settings_path.exists():
        log("config/settings.py exists", "OK")
        return True
    else:
        log("config/settings.py not found", "FAIL")
        return False

def test_output_dirs():
    """Test that output directories exist"""
    log("\nTesting output directories...", "INFO")
    
    dirs = [
        "output",
        "output/scripts",
        "output/videos",
        "output/audio",
        "output/images",
        "output/texts",
        "output/Tex",
        "logs"
    ]
    
    success = True
    for dir_path in dirs:
        path = Path(dir_path)
        if path.exists():
            log(f"{dir_path}/ exists", "OK")
        else:
            log(f"{dir_path}/ not found - creating...", "WARN")
            try:
                path.mkdir(parents=True, exist_ok=True)
                log(f"{dir_path}/ created", "OK")
            except Exception as e:
                log(f"{dir_path}/ failed to create: {e}", "FAIL")
                success = False
    
    return success

def test_core_scripts():
    """Test that core scripts exist"""
    log("\nTesting core scripts...", "INFO")
    
    scripts = [
        "generate_supervised.py",
        "generate_by_category.py",
        "render_all.py",
        "upload_all_videos.py",
        "problem_curator.py",
        "daily_all.py",
        "daily_math.py",
        "daily_physics.py",
    ]
    
    success = True
    for script in scripts:
        path = Path(script)
        if path.exists():
            log(f"{script} exists", "OK")
        else:
            log(f"{script} not found", "FAIL")
            success = False
    
    return success

def test_documentation():
    """Test that key documentation exists"""
    log("\nTesting documentation...", "INFO")
    
    # After consolidation: only 2 essential files
    docs = [
        "README.md",          # Comprehensive guide
        "VIDEO_TEMPLATE.py",  # Code template
    ]
    
    success = True
    for doc in docs:
        path = Path(doc)
        if path.exists():
            log(f"{doc} exists", "OK")
        else:
            log(f"{doc} not found", "FAIL")
            success = False
    
    # Check that old docs are archived
    archive_path = Path("docs/archive")
    if archive_path.exists():
        log("docs/archive/ exists (old docs backed up)", "OK")
    else:
        log("docs/archive/ not found", "WARN")
    
    return success

def test_voice_generator():
    """Test voice generator functionality"""
    log("\nTesting voice generator...", "INFO")
    
    try:
        from src.voice_generator_free import FreeVoiceGenerator
        
        # Test Edge TTS
        log("Testing Edge TTS initialization...", "INFO")
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        log("Edge TTS initialized successfully", "OK")
        
        return True
    except Exception as e:
        log(f"Voice generator test failed: {e}", "FAIL")
        return False

def test_no_broken_imports():
    """Test that removed files aren't imported anywhere"""
    log("\nChecking for broken imports...", "INFO")
    
    removed_modules = [
        "narration_generator_v2",
        "synchronized_generator",
        "unified_generator",
        "audio_sync_generator",
        "audio_sync_manager",
        "timed_voice_generator",
        "shorts_prompt_generator",
        "shorts_quality_validator",
    ]
    
    issues = []
    
    # Check all .py files in project
    for py_file in Path(".").rglob("*.py"):
        if "venv" in str(py_file) or "archive" in str(py_file):
            continue
        
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                for module in removed_modules:
                    if f"from src.{module}" in content or f"import {module}" in content:
                        issues.append(f"{py_file}: imports removed module '{module}'")
        except:
            pass
    
    if issues:
        for issue in issues:
            log(issue, "FAIL")
        return False
    else:
        log("No broken imports found", "OK")
        return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("POST-CLEANUP TEST SUITE")
    print("=" * 60)
    
    results = {
        "Module Imports": test_imports(),
        "Data Files": test_data_files(),
        "Configuration": test_config(),
        "Output Directories": test_output_dirs(),
        "Core Scripts": test_core_scripts(),
        "Documentation": test_documentation(),
        "Voice Generator": test_voice_generator(),
        "No Broken Imports": test_no_broken_imports(),
    }
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:10} {test_name}")
    
    print("=" * 60)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed! Project is working correctly.")
        return 0
    else:
        print(f"\n[WARNING] {total - passed} test(s) failed. Check output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
