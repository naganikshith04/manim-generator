"""
Cleanup Script - Organize Project Structure
Removes temporary files and organizes the project
"""
import os
import shutil
from pathlib import Path

def log(message):
    print(f"[CLEANUP] {message}")

def cleanup():
    log("Starting project cleanup...")
    
    # 1. Remove temporary Python cache files
    log("\n1. Removing Python cache files...")
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            cache_dir = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(cache_dir, ignore_errors=True)
                log(f"  Removed: {cache_dir}")
            except Exception as e:
                log(f"  Skipped (in use): {cache_dir}")
    
    # 2. Remove old/redundant problem files
    log("\n2. Cleaning up data directory...")
    if os.path.exists('data/generated_problems.json'):
        os.remove('data/generated_problems.json')
        log("  Removed: data/generated_problems.json (merged into problems.json)")
    
    if os.path.exists('data/physics'):
        shutil.rmtree('data/physics')
        log("  Removed: data/physics/ (merged into problems.json)")
    
    # 3. Organize fix scripts into a folder
    log("\n3. Organizing fix scripts...")
    os.makedirs('utils', exist_ok=True)
    fix_scripts = [
        'check_categories.py',
        'fix_physics_categories.py',
        'fix_problem_fields.py',
        'add_missing_fields.py',
        'merge_problems.py'
    ]
    
    for script in fix_scripts:
        if os.path.exists(script):
            shutil.move(script, f'utils/{script}')
            log(f"  Moved: {script} -> utils/")
    
    # 4. Create organized folder structure
    log("\n4. Ensuring folder structure...")
    folders = [
        'output/scripts',
        'output/videos',
        'logs',
        'data',
        'utils'
    ]
    
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        log(f"  Created/verified: {folder}/")
    
    # 5. Remove old supervised result files from root
    log("\n5. Cleaning up old result files...")
    for file in os.listdir('.'):
        if file.startswith('supervised_') and file.endswith('.json'):
            dest = f'logs/{file}'
            shutil.move(file, dest)
            log(f"  Moved: {file} -> logs/")
    
    log("\n✓ Cleanup complete!")
    log("\nProject structure:")
    log("  manim-generator/")
    log("    ├── daily_all.py          (Master automation)")
    log("    ├── daily_math.py         (Math automation)")
    log("    ├── daily_physics.py      (Physics automation)")
    log("    ├── generate_supervised.py (Core generator)")
    log("    ├── problem_curator.py    (Problem generator)")
    log("    ├── data/")
    log("    │   ├── problems.json     (128 problems)")
    log("    │   └── used_problems.json")
    log("    ├── output/")
    log("    │   ├── scripts/          (Generated .py files)")
    log("    │   └── videos/           (Rendered videos)")
    log("    ├── logs/                 (Automation logs)")
    log("    ├── utils/                (Helper scripts)")
    log("    └── src/                  (AI agents)")

if __name__ == "__main__":
    cleanup()
