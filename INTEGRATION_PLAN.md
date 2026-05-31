# DSA Topics Integration Plan

**Goal:** Merge youtube-dsa research topics into existing manim-generator pipeline

## Current State

### Existing (manim-generator)
- ✅ Full pipeline: orchestrator, renderer, uploader
- ✅ Shorts format: 1080x1920, 60fps
- ✅ Free TTS: Edge TTS
- ✅ AI agents: Claude + Gemini
- ✅ Domains: Math, Physics, Chemistry
- ✅ Quality control + self-healing

### New (youtube-dsa)
- ✅ 40 validated computing topics (8.0+ scores)
- ✅ Categories: OS, Hardware, Networking, Memory, Security, etc.
- ✅ Viral hooks + visual elements mapped
- ✅ Integration research (Manim best practices)

## Integration Steps

### Phase 1: Merge Topic Libraries (2-3 hours)

1. **Create DSA domain adapter**
   ```python
   # src/dsa_domain.py
   class DSADomain:
       """Computing/DSA domain for manim-generator"""
       
       def load_topics(self):
           # Load from ~/workspace/youtube-dsa/topics_validated.json
           # Transform to problems.json format
           
       def generate_script_prompt(self, topic):
           # Transform topic → AI prompt
           # Use topic['visual_elements'], topic['key_insight']
           
       def build_manim_template(self, topic):
           # topic → Manim scene class
           # Use manim-dsa (Array, Graph, etc.)
   ```

2. **Extend data/problems.json**
   - Add DSA category
   - Convert 40 topics to problems.json schema
   - Map visual_elements → Manim components

3. **Update daily automation**
   ```python
   # daily_dsa.py
   from src.dsa_domain import DSADomain
   
   domain = DSADomain()
   topics = domain.load_topics()
   
   # Use existing orchestrator
   orchestrator.generate(topics, count=5)
   ```

### Phase 2: Template Enhancement (4-6 hours)

1. **Create DSA-specific Manim templates**
   ```python
   # templates/dsa/
   ├── memory_visualization.py  # RAM, cache, memory hierarchy
   ├── network_flow.py          # Packets, TCP, routing
   ├── os_internals.py          # Processes, interrupts, scheduling
   ├── hardware_diagram.py      # CPU pipeline, SSD cells
   └── security_demo.py         # Encryption, race conditions
   ```

2. **Integrate manim-dsa components**
   - Arrays for memory diagrams
   - Graphs for network topology
   - Trees for file systems
   - Custom shapes for hardware

3. **Audio sync for technical terms**
   - Slow down on complex terms (e.g., "speculative execution")
   - Highlight keywords visually when spoken

### Phase 3: AI Prompt Tuning (3-4 hours)

1. **DSA-specific prompt engineering**
   ```python
   # src/prompts/dsa_prompts.py
   
   DSA_SYSTEM_PROMPT = """
   You are generating Manim scripts for 60-90 second YouTube Shorts
   explaining behind-the-scenes computing concepts.
   
   Requirements:
   - Use visual metaphors (e.g., "cache miss = driving to next city")
   - Start with relatable hook (e.g., "Every time you press a key...")
   - Build to "aha!" moment (e.g., "...pauses the CPU mid-instruction")
   - Use manim-dsa for data structures (Array, Graph, etc.)
   - Sync narration with visual reveals
   - Target 70-85 seconds duration
   
   Visual elements available: {visual_elements}
   Key insight to reveal: {key_insight}
   """
   ```

2. **Example generation**
   - Use top-10 validated topics as few-shot examples
   - Show Claude/Gemini successful script patterns

3. **Quality metrics for DSA**
   - Technical accuracy
   - Visual clarity (are animations self-explanatory?)
   - Hook strength (measured by surprise factor)
   - Timing (60-90 second target)

### Phase 4: Testing & Validation (2-3 hours)

1. **Prototype 3 videos**
   - "Password in RAM" (8.4 score - security hook)
   - "CPU branch prediction" (8.3 - hardware speculation)
   - "Race conditions" (8.4 - concurrency drama)

2. **Validate pipeline**
   ```bash
   python daily_dsa.py --count 3 --render --upload-private
   ```

3. **Review output**
   - Animation quality
   - Audio sync
   - Duration accuracy
   - Technical correctness

4. **Iterate templates**
   - Fix timing issues
   - Improve visual clarity
   - Adjust pacing

### Phase 5: Batch Generation (1-2 hours)

1. **Generate 10 DSA shorts**
   ```bash
   python daily_dsa.py --count 10 --category dsa
   ```

2. **Upload as private**
   - Review before publishing
   - A/B test thumbnails
   - Optimize titles/descriptions

3. **Monitor early performance**
   - View duration
   - Engagement rate
   - Comments/feedback

## File Structure After Integration

```
manim-generator/
├── data/
│   ├── problems.json          # Extended with 40 DSA topics
│   └── dsa_topics.json        # Copy of validated topics
│
├── src/
│   ├── dsa_domain.py          # NEW: DSA domain adapter
│   ├── prompts/
│   │   └── dsa_prompts.py     # NEW: DSA-specific prompts
│   └── [existing files]
│
├── templates/
│   └── dsa/                   # NEW: DSA Manim templates
│       ├── memory_*.py
│       ├── network_*.py
│       ├── os_*.py
│       └── hardware_*.py
│
├── daily_dsa.py               # NEW: DSA automation script
├── config/
│   └── dsa_config.py          # NEW: DSA-specific settings
│
└── [existing files]
```

## Integration Advantages

**Reuse existing infrastructure:**
- ✅ No need to rebuild renderer (already Shorts-optimized)
- ✅ No need to rebuild uploader (OAuth already working)
- ✅ No need to rebuild TTS (Edge TTS free & integrated)
- ✅ Quality control already built-in
- ✅ Self-healing on failures
- ✅ Batch processing ready

**Focus effort on:**
- DSA domain adapter (topic → Manim script)
- DSA-specific templates (memory, network, OS, hardware)
- Prompt tuning for computing concepts
- Visual metaphor library

## Estimated Effort

| Phase | Hours | Status |
|-------|-------|--------|
| Phase 1: Merge Topics | 2-3h | Not started |
| Phase 2: Templates | 4-6h | Not started |
| Phase 3: Prompts | 3-4h | Not started |
| Phase 4: Testing | 2-3h | Not started |
| Phase 5: Batch Gen | 1-2h | Not started |
| **Total** | **12-18h** | **~2-3 days part-time** |

## Next Steps

1. [ ] Create `src/dsa_domain.py` adapter
2. [ ] Convert 40 topics → problems.json format
3. [ ] Create first DSA template (memory visualization)
4. [ ] Test with "Password in RAM" topic
5. [ ] Generate 3 prototype videos
6. [ ] Review & iterate
7. [ ] Batch generate 10 videos
8. [ ] Upload as private for review

## Success Criteria

- ✅ Pipeline generates DSA videos with same quality as Math/Physics
- ✅ AI agents successfully understand computing domain
- ✅ Manim animations accurately visualize technical concepts
- ✅ Audio sync works for technical terminology
- ✅ Videos stay within 60-90 second target
- ✅ First 3 prototypes score 8.0+ on manual review
