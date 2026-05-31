# Quick Start: Generate 3 DSA Videos

## Step 1: Install System Dependencies (ONE TIME)

```bash
sudo apt-get update
sudo apt-get install -y libcairo2-dev libpango1.0-dev pkg-config ffmpeg
```

## Step 2: Install Python Packages (ONE TIME)

```bash
cd ~/.openclaw/workspace/manim-generator
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install manim manim-voiceover edge-tts
```

## Step 3: Generate 3 Test Videos

### Option A: Simple test scenes (5 seconds each)

```bash
source ~/.openclaw/workspace/manim-generator/venv/bin/activate
cd ~/.openclaw/workspace/manim-generator

# Generate 3 simple test videos
manim -ql test_dsa_quick.py DSATest1
manim -ql test_dsa_quick.py DSATest2  
manim -ql test_dsa_quick.py DSATest3

# Videos will be in: media/videos/test_dsa_quick/480p15/
```

### Option B: Full DSA prototype (75 seconds)

```bash
source ~/.openclaw/workspace/manim-generator/venv/bin/activate
cd ~/.openclaw/workspace/manim-generator

# Generate full "Password in RAM" video
manim -ql dsa_004_password_in_ram.py DSA004PasswordInRAM

# Video will be in: media/videos/dsa_004_password_in_ram/480p15/
```

### Option C: Batch generate from problems.json (uses AI agents)

```bash
source ~/.openclaw/workspace/manim-generator/venv/bin/activate
cd ~/.openclaw/workspace/manim-generator

# Generate 3 DSA videos using AI
python3 generate_by_category.py --category dsa --count 3 --quality ql
```

## Step 4: Send to Telegram

Once videos are generated, I can send them to your Telegram (@nik04_openclaw_bot).

Just let me know which videos you want sent!

---

## One-Liner (After Step 1 & 2 are done)

```bash
cd ~/.openclaw/workspace/manim-generator && \
source venv/bin/activate && \
manim -ql test_dsa_quick.py DSATest1 DSATest2 DSATest3 && \
ls -lh media/videos/test_dsa_quick/480p15/*.mp4
```

---

## Troubleshooting

**"cairo not found"** → Run Step 1 (needs sudo)  
**"manim: command not found"** → Run Step 2 and activate venv  
**"No such file"** → Check you're in ~/.openclaw/workspace/manim-generator  

---

## What's Ready

✅ 30 DSA topics in problems.json  
✅ 19 visualization components built  
✅ 1 prototype scene (Password in RAM)  
✅ 3 test scenes (simple title cards)  
✅ Full pipeline (AI → Render → Upload)  

**Missing:** System dependencies (Step 1) - needs sudo
