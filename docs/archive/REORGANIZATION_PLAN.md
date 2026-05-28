# Project Reorganization Plan

**Analysis Date:** May 28, 2026  
**Goal:** Eliminate redundancies, consolidate functionality, simplify structure

---

## Identified Redundancies

### 1. **Voice Generation Modules (CRITICAL)**

**Current:**
- `src/voice_generator.py` - Paid services (ElevenLabs, OpenAI)
- `src/voice_generator_free.py` - Free services (Edge TTS, gTTS)

**Problem:** Two separate modules doing the same thing

**Solution:** Merge into single `src/voice_service.py`
```python
class VoiceService:
    # Unified interface for all voice services
    # Supports: edge-tts, gtts, elevenlabs, openai
```

**Impact:** Update imports in `generate_supervised.py`

---

### 2. **Narration Generation (DUPLICATE)**

**Current:**
- `src/narration_generator.py` - Template-based narration generation
- `src/ai_agents.py` → `NarrationScriptGenerator` - AI-based narration

**Problem:** Two different ways to generate narration

**Solution:** **Keep** `narration_generator.py` (used actively)
- **Remove** `NarrationScriptGenerator` from `ai_agents.py` (redundant)
- Focus on one approach per file

**Impact:** Minimal - `NarrationScriptGenerator` not actively used

---

### 3. **Script Generation (OVERLAP)**

**Current:**
- `src/script_builder.py` - Template-based Manim scripts
- `src/ai_agents.py` → `ManimCodeGenerator` - AI-generated scripts

**Problem:** Both generate Manim scripts

**Analysis:**
- `script_builder.py` - Old template approach (likely unused)
- `ManimCodeGenerator` - Modern AI approach (actively used)

**Solution:** **Remove** `script_builder.py` entirely
- Use only AI generation via `ManimCodeGenerator`

**Impact:** Check if `script_builder.py` is referenced anywhere

---

### 4. **Daily Automation Scripts (REDUNDANT)**

**Current:**
- `daily_all.py` - Generates all categories
- `daily_math.py` - Math only
- `daily_physics.py` - Physics only

**Problem:** 3 scripts doing the same thing with different filters

**Solution:** Consolidate into ONE flexible script
```bash
# New unified approach
python daily.py --domains math,physics --count 10
python daily.py --domains all --count 20
```

**Impact:** Simpler automation, fewer files

---

### 5. **Cleanup Scripts (DUPLICATE)**

**Current:**
- `cleanup.py` - Old cleanup (moves fix scripts)
- `cleanup_project.py` - New comprehensive cleanup

**Solution:** 
- **Keep** `cleanup_project.py` (better, more comprehensive)
- **Remove** `cleanup.py` (old, limited)

---

### 6. **Render Scripts (DUPLICATE)**

**Current:**
- `render_all.py` - Batch rendering
- `render_script.py` - Single rendering

**Analysis:**
- `render_all.py` - Used for batch operations
- `render_script.py` - Likely redundant with `manim_renderer.py`

**Solution:** **Remove** `render_script.py`
- Use `render_all.py` for batch
- Use `manim_renderer.py` directly for single renders

---

### 7. **Documentation Redundancies**

**Current Documentation (11 files):**
- README.md
- COMMANDS.md
- VIDEO_GENERATION_RULES.md
- VIDEO_TEMPLATE.py
- ADD_PROBLEMS.md
- ADD_CATEGORIES.md
- DOCS_INDEX.md
- MIGRATION_GUIDE.md
- CHANGELOG.md
- AUDIO-SYNC-GUIDE.md
- VIRAL_PROBLEM_GUIDE.md
- DAILY_AUTOMATION.md

**Problems:**
- `VIRAL_PROBLEM_GUIDE.md` - Specific, could be merged
- `DAILY_AUTOMATION.md` - Redundant with README automation section
- `MIGRATION_GUIDE.md` - One-time guide, archive it

**Solution:** Consolidate into core docs
- Merge `DAILY_AUTOMATION.md` into README
- Move `MIGRATION_GUIDE.md` to archive (historical)
- Merge `VIRAL_PROBLEM_GUIDE.md` into `ADD_PROBLEMS.md`

---

## Reorganization Actions

### Phase 1: Merge Voice Services ✓
```bash
# Create unified voice_service.py
# Update all imports
# Remove voice_generator.py and voice_generator_free.py
```

### Phase 2: Clean AI Agents ✓
```bash
# Remove NarrationScriptGenerator from ai_agents.py
# Keep ManimCodeGenerator
# Simplify ai_agents.py
```

### Phase 3: Remove Unused Scripts ✓
```bash
# Remove script_builder.py (AI generation only)
# Remove render_script.py (use render_all.py)
# Remove cleanup.py (use cleanup_project.py)
```

### Phase 4: Consolidate Daily Scripts ✓
```bash
# Create unified daily.py
# Remove daily_all.py, daily_math.py, daily_physics.py
```

### Phase 5: Streamline Documentation ✓
```bash
# Merge redundant docs
# Archive one-time guides
# Update DOCS_INDEX.md
```

---

## New Simplified Structure

```
manim-generator/
├── Core Scripts (4 files) - DOWN FROM 8
│   ├── generate.py              # Main generator (unified)
│   ├── daily.py                 # Daily automation (unified)
│   ├── render_all.py            # Batch rendering
│   └── upload_all.py            # YouTube uploads
│
├── Utilities (2 files)
│   ├── problem_curator.py       # Problem management
│   └── cleanup_project.py       # Project cleanup
│
├── Source Code (10 files) - DOWN FROM 12
│   ├── voice_service.py         # UNIFIED voice (all services)
│   ├── narration_generator.py   # Narration generation
│   ├── ai_agents.py            # AI code generation only
│   ├── supervisor_agent.py     # Quality control
│   ├── manim_renderer.py       # Rendering
│   ├── orchestrator.py         # Workflow orchestration
│   ├── problem_generator.py    # Problem selection
│   ├── quality_validator.py    # Validation
│   ├── edge_tts_service.py     # Edge TTS implementation
│   └── youtube_uploader.py     # YouTube uploads
│
├── Documentation (7 files) - DOWN FROM 11
│   ├── README.md               # Main docs (with automation)
│   ├── COMMANDS.md             # Command reference
│   ├── VIDEO_TEMPLATE.py       # Template
│   ├── ADD_PROBLEMS.md         # Problem guide (with viral tips)
│   ├── ADD_CATEGORIES.md       # Categories
│   ├── DOCS_INDEX.md           # Index
│   └── AUDIO-SYNC-GUIDE.md     # Technical guide
│
└── Archived (docs/archive/)
    ├── MIGRATION_GUIDE.md      # Historical
    ├── VIRAL_PROBLEM_GUIDE.md  # Merged into ADD_PROBLEMS
    └── DAILY_AUTOMATION.md     # Merged into README
```

---

## File Count Reduction

| Category | Before | After | Reduction |
|----------|--------|-------|-----------|
| Core Scripts | 8 | 4 | **-50%** |
| src/ modules | 12 | 10 | **-17%** |
| Documentation | 11 | 7 | **-36%** |
| **Total Impact** | **31** | **21** | **-32%** |

---

## Benefits

✅ **Simpler Structure** - Fewer files to navigate
✅ **No Duplication** - One way to do each thing
✅ **Easier Maintenance** - Less code to maintain
✅ **Clearer Organization** - Obvious where everything is
✅ **Better Performance** - Less redundant loading

---

## Implementation Steps

### Step 1: Create Unified Voice Service
1. Create `src/voice_service.py` merging both voice generators
2. Update imports in all files
3. Test voice generation
4. Remove old files

### Step 2: Simplify AI Agents
1. Remove `NarrationScriptGenerator` from `ai_agents.py`
2. Keep only `ManimCodeGenerator` 
3. Update imports

### Step 3: Remove Unused Files
1. Delete `script_builder.py`
2. Delete `render_script.py`
3. Delete `cleanup.py`
4. Update any references

### Step 4: Consolidate Daily Scripts
1. Create unified `daily.py` with arguments
2. Update automation scripts
3. Remove individual daily scripts

### Step 5: Merge Documentation
1. Merge content into core docs
2. Move historical docs to archive
3. Update DOCS_INDEX.md

---

## Testing After Reorganization

Run comprehensive test suite:
```bash
python test_after_cleanup.py
```

All 8 tests must pass:
- ✅ Module Imports
- ✅ Data Files
- ✅ Configuration
- ✅ Output Directories
- ✅ Core Scripts
- ✅ Documentation
- ✅ Voice Generator
- ✅ No Broken Imports

---

## Estimated Time

- **Phase 1** (Voice): 30 minutes
- **Phase 2** (AI): 15 minutes
- **Phase 3** (Remove): 10 minutes
- **Phase 4** (Daily): 20 minutes
- **Phase 5** (Docs): 15 minutes
- **Testing**: 10 minutes

**Total: ~1.5 hours**

---

## Risk Assessment

**Low Risk:**
- Documentation merging
- Removing unused files
- Consolidating daily scripts

**Medium Risk:**
- Merging voice generators (many imports to update)
- Removing script_builder.py (need to verify unused)

**Mitigation:**
- Comprehensive testing after each phase
- Git commits after each successful change
- Keep backup of old files in archive

---

**Ready to proceed with reorganization?**
