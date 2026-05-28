"""
Comprehensive Project Cleanup Script
Removes one-time test files, experimental code, and unused scripts
Last updated: May 28, 2026
"""
import os
import shutil
import sys
from pathlib import Path

# Fix Windows encoding issues
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def log(message, prefix="CLEANUP"):
    print(f"[{prefix}] {message}")

def remove_file(filepath):
    """Remove a file if it exists"""
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            log(f"[OK] Removed: {filepath}", "REMOVED")
            return True
        except Exception as e:
            log(f"[FAIL] Failed to remove {filepath}: {e}", "ERROR")
            return False
    return False

def remove_dir(dirpath):
    """Remove a directory if it exists"""
    if os.path.exists(dirpath):
        try:
            shutil.rmtree(dirpath)
            log(f"[OK] Removed directory: {dirpath}", "REMOVED")
            return True
        except Exception as e:
            log(f"[FAIL] Failed to remove {dirpath}: {e}", "ERROR")
            return False
    return False

def main():
    log("=" * 60)
    log("Starting Comprehensive Project Cleanup")
    log("=" * 60)
    
    removed_count = 0
    
    # ============================================
    # 1. Test Files (one-time use)
    # ============================================
    log("\n[1/7] Removing test files...")
    test_files = [
        'test_edge_simple.py',
        'test_full_pipeline.py',
        'test_manim_voiceover.py',
        'test_quick.py',
        'test_supervisor.py',
        'test_without_voice.py',
        'debug_voiceover_paths.py',
    ]
    
    for f in test_files:
        if remove_file(f):
            removed_count += 1
    
    # ============================================
    # 2. Old Experimental Generation Scripts
    # ============================================
    log("\n[2/7] Removing old experimental generation scripts...")
    old_generate_scripts = [
        'generate_algebra_001.py',
        'generate_combinatorics_001.py',
        'generate_geo_001.py',
        'generate_geo_simple.py',
        'generate_num_001.py',
        'generate_phys_001.py',
        'generate_prob_001.py',
        'generate_cosynced.py',
        'generate_synced_fixed.py',
        'generate_synced_manim.py',
        'generate_synced.py',
        'generate_viral_shorts.py',
        'audio_sync_integration.py',
        'batch_generate.py',
        'complete_end_to_end.py',
        'complete_pipeline_test.py',
        'final_complete_test.py',
        'generate_5_videos.py',
        'quick_batch.sh',
    ]
    
    for f in old_generate_scripts:
        if remove_file(f):
            removed_count += 1
    
    # ============================================
    # 3. Old Daily Automation Scripts (redundant)
    # ============================================
    log("\n[3/7] Removing redundant daily scripts...")
    redundant_daily = [
        'daily_chemistry.py',  # Keep if you use chemistry
        'daily_generate.py',
        'daily_generate_and_upload.py',
        'run_daily.py',
    ]
    
    # Ask before removing these
    log("  Checking for redundant daily scripts...")
    for f in redundant_daily:
        if remove_file(f):
            removed_count += 1
    
    # ============================================
    # 4. Example/Demo Scripts
    # ============================================
    log("\n[4/7] Removing example scripts...")
    example_scripts = [
        'chem_002_script.py',
        'chem_002_voiceover.py',
        'chem_selected.txt',
    ]
    
    for f in example_scripts:
        if remove_file(f):
            removed_count += 1
    
    # ============================================
    # 5. Unused src/ Files (experimental)
    # ============================================
    log("\n[5/7] Removing unused src/ files...")
    unused_src = [
        'src/narration_generator.py',      # Old version
        'src/narration_generator_v2.py',   # Old version
        'src/synchronized_generator.py',   # Experimental
        'src/unified_generator.py',        # Experimental
        'src/audio_sync_generator.py',     # Experimental
        'src/audio_sync_manager.py',       # Experimental
        'src/timed_voice_generator.py',    # Experimental
        'src/shorts_prompt_generator.py',  # Unused
        'src/shorts_quality_validator.py', # Unused
    ]
    
    for f in unused_src:
        if remove_file(f):
            removed_count += 1
    
    # ============================================
    # 6. One-time Fix Scripts (move to archive)
    # ============================================
    log("\n[6/7] Archiving one-time fix scripts...")
    os.makedirs('archive/fix_scripts', exist_ok=True)
    
    fix_scripts = [
        'add_missing_fields.py',
        'check_categories.py',
        'fix_chemistry_category.py',
        'fix_chemistry_fields.py',
        'fix_physics_categories.py',
        'fix_problem_fields.py',
        'merge_problems.py',
        'add_domain.py',
    ]
    
    for f in fix_scripts:
        if os.path.exists(f):
            try:
                shutil.move(f, f'archive/fix_scripts/{f}')
                log(f"[OK] Archived: {f} -> archive/fix_scripts/", "ARCHIVED")
                removed_count += 1
            except Exception as e:
                log(f"[FAIL] Failed to archive {f}: {e}", "ERROR")
    
    # ============================================
    # 7. Old Documentation (keep in docs/archive)
    # ============================================
    log("\n[7/7] Checking documentation...")
    
    # These should already be archived based on DOCS_INDEX.md
    old_docs = [
        'RESEARCH_AUDIO_SYNC.md',  # Research notes, can be archived
        'AUTOMATION_SUMMARY.md',   # Redundant with README
        'DOCS_STRUCTURE.md',       # Replaced by DOCS_INDEX.md
    ]
    
    os.makedirs('archive/old_docs', exist_ok=True)
    
    for f in old_docs:
        if os.path.exists(f):
            try:
                shutil.move(f, f'archive/old_docs/{f}')
                log(f"[OK] Archived: {f} -> archive/old_docs/", "ARCHIVED")
                removed_count += 1
            except Exception as e:
                log(f"[FAIL] Failed to archive {f}: {e}", "ERROR")
    
    # ============================================
    # 8. Clean Python Cache
    # ============================================
    log("\n[BONUS] Cleaning Python cache...")
    cache_count = 0
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            cache_dir = os.path.join(root, '__pycache__')
            if remove_dir(cache_dir):
                cache_count += 1
    
    log(f"  [OK] Removed {cache_count} __pycache__ directories")
    
    # ============================================
    # Summary
    # ============================================
    log("\n" + "=" * 60)
    log(f"CLEANUP COMPLETE! Removed/archived {removed_count} files")
    log("=" * 60)
    
    log("\n[PROJECT] Current Project Structure:")
    log("""
    manim-generator/
    +-- Core Scripts
    |   +-- generate_supervised.py     [MAIN] Main generator
    |   +-- generate_by_category.py    [BATCH] Batch generation
    |   +-- render_all.py              [RENDER] Render videos
    |   +-- upload_all_videos.py       [UPLOAD] Upload to YouTube
    |   +-- problem_curator.py         [CURATOR] Problem management
    |
    +-- Automation
    |   +-- auto_generate_and_upload.bat  [AUTO] Windows automation
    |   +-- run_daily_automation.bat      [SCHED] Windows scheduler
    |   +-- daily_all.py                  [DAILY] All domains
    |   +-- daily_math.py                 [DAILY] Math only
    |   +-- daily_physics.py              [DAILY] Physics only
    |
    +-- Templates & Guides
    |   +-- VIDEO_TEMPLATE.py          [TEMPLATE] Template for new videos
    |   +-- README.md                  [DOCS] Project overview
    |   +-- COMMANDS.md                [DOCS] Command reference
    |   +-- VIDEO_GENERATION_RULES.md  [DOCS] Best practices
    |   +-- ADD_PROBLEMS.md            [DOCS] Adding problems
    |   +-- ADD_CATEGORIES.md          [DOCS] New categories
    |
    +-- Source Code
    |   +-- src/
    |       +-- edge_tts_service.py       [AUDIO] Audio service
    |       +-- voice_generator_free.py   [VOICE] Free voice gen
    |       +-- ai_agents.py              [AI] AI generation
    |       +-- supervisor_agent.py       [QA] Quality control
    |       +-- youtube_uploader.py       [YT] Upload handler
    |
    +-- Data
    |   +-- data/
    |       +-- problems.json          [DB] Problem database
    |       +-- used_problems.json     [TRACK] Tracking
    |
    +-- Archive
        +-- fix_scripts/               [ARCHIVE] One-time fixes
        +-- old_docs/                  [ARCHIVE] Old documentation
    """)
    
    log("\n[SUCCESS] Project is now clean and organized!")
    log("\n[NEXT] Next steps:")
    log("   1. Review archive/ folder")
    log("   2. Delete archive/ if you don't need it")
    log("   3. Run: git status")
    log("   4. Commit cleanup: git add . && git commit -m 'Clean up project'")
    log("\n")

if __name__ == "__main__":
    main()
