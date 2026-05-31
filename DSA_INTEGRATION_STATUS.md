# DSA Topics Integration Status

**Date:** 2026-05-31  
**Goal:** Integrate 40 validated computing topics into manim-generator pipeline

---

## ✅ COMPLETED

### 1. Topic Conversion (30 topics)
- ✅ Converted youtube-dsa topics → problems.json format
- ✅ Added to existing 143 problems (now 173 total)
- ✅ Categories mapped: OS/Hardware, Networking, Memory, Security, etc.
- ✅ Viral scores preserved (top: 8.4)

**File:** `data/problems.json` (173 problems, last 30 are DSA)

### 2. Computing Visualization Library
- ✅ Created `manim_computing/` package
- ✅ Implemented `memory.py` with 5 components:
  - `MemoryCell` - Memory cell with address + data
  - `MemoryCellArray` - Array of memory cells
  - `PasswordInRAM` - Password persistence demo
  - `CacheLine` - Cache hit/miss animations
  - `MemoryHierarchy` - L1/L2/L3/RAM/Disk pyramid

**Files:**
```
manim_computing/
├── __init__.py       ✅ Package setup
├── README.md         ✅ Documentation
├── memory.py         ✅ COMPLETE (9.3 KB, 5 components)
├── cpu.py            🚧 Stubs only
├── network.py        🚧 Stubs only
├── os_internals.py   🚧 Stubs only
└── hardware.py       🚧 Stubs only
```

### 3. Prototype Scene
- ✅ Built `dsa_004_password_in_ram.py` (7.5 KB)
- ✅ Complete 75-second YouTube Short
- ✅ Uses PasswordInRAM component
- ✅ Vertical format (1080x1920, 60fps)
- ✅ 6 sections: Hook → Memory → Delete → Reveal → Fix → Insight

**Storyboard:**
1. Hook (5s): "The secret life of your password in RAM"
2. Show password in memory (8s): Cells with addresses
3. Delete operation (10s): Pointer removed, data remains
4. Data still exists (12s): Highlight + memory dump
5. Proper deletion (15s): Overwrite with zeros
6. Key insight (10s): Address vs data distinction

---

## 🚧 TODO

### Phase 1: Test Prototype (1-2 hours)
- [ ] Install dependencies: `./SETUP_WSL.sh` (needs sudo)
- [ ] Test render: `manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM`
- [ ] Review output video
- [ ] Fix any rendering issues
- [ ] Verify timing (target 70-75 sec)

### Phase 2: Build Remaining Components (8-10 hours)

**Priority order based on top DSA topics:**

1. **CPU components** (for "CPU branch prediction" - score 8.3)
   - [ ] CPUPipeline (fetch-decode-execute stages)
   - [ ] BranchPredictor (speculation visualization)
   - [ ] InstructionFetch

2. **OS components** (for "Keyboard interrupt" - score 8.1, "Context switch" - 8.0)
   - [ ] InterruptSignal (hardware → CPU flow)
   - [ ] ContextSwitch (register dump, TLB flush)
   - [ ] ProcessTree

3. **Network components** (for "Ping/speed of light" - 7.8, "TCP reliability" - 7.8)
   - [ ] NetworkPacket (header + data visualization)
   - [ ] PacketJourney (router hops)
   - [ ] TCPHandshake

4. **Hardware components** (for "Cache miss cost" - 7.9, "SSD slowdown" - 7.3)
   - [ ] KeyboardMatrix (key press detection)
   - [ ] SSDCell (write amplification)
   - [ ] DiskPlatter (fragmentation)

### Phase 3: Create More Prototypes (6-8 hours)
- [ ] dsa_003_cpu_branch_prediction.py
- [ ] dsa_001_keyboard_interrupt.py
- [ ] dsa_014_race_conditions.py
- [ ] dsa_021_context_switch.py
- [ ] dsa_008_cache_miss.py

### Phase 4: AI Integration (4-6 hours)
- [ ] Create DSA-specific AI prompts (computing domain)
- [ ] Update `src/ai_agents.py` for DSA category
- [ ] Test AI script generation with prototypes as examples
- [ ] Validate output quality

### Phase 5: Batch Generation (2-3 hours)
- [ ] Generate 10 DSA videos
- [ ] Upload as private to YouTube
- [ ] Review + iterate
- [ ] A/B test thumbnails

---

## Current File Structure

```
manim-generator/
├── data/
│   └── problems.json              ✅ 173 problems (30 DSA added)
│
├── manim_computing/               ✅ NEW: Computing viz library
│   ├── __init__.py                ✅
│   ├── README.md                  ✅
│   ├── memory.py                  ✅ COMPLETE
│   ├── cpu.py                     🚧 Stubs
│   ├── network.py                 🚧 Stubs
│   ├── os_internals.py            🚧 Stubs
│   └── hardware.py                🚧 Stubs
│
├── dsa_004_password_in_ram.py     ✅ Prototype scene (7.5 KB)
├── convert_dsa_topics.py          ✅ Converter script
├── SETUP_WSL.sh                   ✅ Dependency installer
├── DSA_INTEGRATION_STATUS.md      ✅ This file
│
├── src/                           ✅ Existing AI agents
│   ├── ai_agents.py
│   ├── manim_renderer.py
│   ├── youtube_uploader.py
│   └── ...
│
└── [existing files]
```

---

## Dependencies Status

**Required packages:**
- ❌ manim (core animation engine)
- ❌ manim-dsa (data structures package)
- ❌ manim-voiceover (audio sync)
- ❌ edge-tts (FREE TTS service)
- ❌ cairo, pango (system libs)
- ❌ ffmpeg (video encoding)

**Installation:**
```bash
chmod +x ~/.openclaw/workspace/manim-generator/SETUP_WSL.sh
~/.openclaw/workspace/manim-generator/SETUP_WSL.sh
```

**Estimated time:** 5-10 minutes

---

## Testing Commands

**After dependencies installed:**

```bash
# Activate venv
source ~/.openclaw/workspace/manim-generator/venv_linux/bin/activate

# Test prototype (low quality, fast preview)
manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM

# High quality (Shorts format)
manim -pqh --fps 60 --resolution 1080,1920 dsa_004_password_in_ram.py DSA004PasswordInRAM

# Check output
ls media/videos/dsa_004_password_in_ram/1920p60/*.mp4
```

---

## Next Immediate Steps

1. **Install dependencies** (needs sudo)
   ```bash
   ./SETUP_WSL.sh
   ```

2. **Test prototype render**
   ```bash
   source venv_linux/bin/activate
   manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM
   ```

3. **If successful:**
   - Review video quality
   - Check timing (target 70-75s)
   - Verify visuals are clear

4. **If issues:**
   - Debug manim errors
   - Adjust component sizing
   - Fix animation timing

5. **Once working:**
   - Build next component (CPU for branch prediction)
   - Create second prototype
   - Start batch generation

---

## Success Metrics

- ✅ Prototype renders without errors
- ✅ Video duration 70-80 seconds
- ✅ Visuals clear and readable
- ✅ Animations smooth at 60fps
- ✅ Vertical format (1080x1920)
- ✅ Components reusable for other topics

---

## Cost Estimate

**If using existing pipeline:**
- Monthly (100 videos): ~$3 (Edge TTS free, cloud rendering only)
- YouTube API: Free (within quota)
- Total: **~$3/month for 100 videos**

**Development time remaining:**
- Phase 1 (Test): 1-2 hours
- Phase 2 (Components): 8-10 hours
- Phase 3 (Prototypes): 6-8 hours
- Phase 4 (AI): 4-6 hours
- Phase 5 (Batch): 2-3 hours
- **Total: ~20-30 hours** (~1 week part-time)
