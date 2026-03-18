# Windows Installation Guide 🪟

## Common Issue: Build Tools Required

If you see this error:
```
error: Microsoft Visual C++ 14.0 or greater is required
```

**This is because Manim needs to compile some C++ dependencies on Windows.**

## Solution 1: Install Microsoft C++ Build Tools (Recommended)

### Quick Install
1. Download Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Run installer
3. Select "Desktop development with C++"
4. Install (requires ~7GB, takes 15-30 mins)
5. Restart terminal
6. Run: `pip install -r requirements.txt`

### Detailed Steps
1. **Download**: Go to https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. **Run Installer**: `vs_BuildTools.exe`
3. **Select Workload**: Check "Desktop development with C++"
4. **Optional Components** (in right panel):
   - MSVC v143 - VS 2022 C++ x64/x86 build tools
   - Windows 10 SDK
5. **Install**: Click Install (this will take 15-30 minutes)
6. **Restart**: Close and reopen your terminal/command prompt
7. **Try Again**: 
   ```bash
   cd manim-shorts-generator
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Solution 2: Use Pre-built Wheels (Faster)

Install Manim and its dependencies using pre-built wheels:

```bash
# Activate your venv
venv\Scripts\activate

# Install manim first (will handle most dependencies)
pip install manim

# Then install AI and other dependencies separately
pip install elevenlabs openai google-api-python-client google-auth-oauthlib google-auth-httplib2
pip install python-dotenv requests pydantic schedule
pip install anthropic google-generativeai boto3
```

## Solution 3: Use Conda (Alternative)

If you have Anaconda/Miniconda:

```bash
# Create conda environment
conda create -n manim-shorts python=3.11
conda activate manim-shorts

# Install dependencies
conda install -c conda-forge manim
pip install -r requirements.txt
```

## Solution 4: Minimal Installation (Without Manim Rendering)

If you just want to test the AI agents and voice generation without video rendering:

```bash
# Install only non-Manim dependencies
pip install elevenlabs openai
pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
pip install python-dotenv requests pydantic schedule
pip install anthropic google-generativeai boto3

# Test AI agents (no rendering)
python src/ai_agents.py
python src/orchestrator.py --dry-run --test
```

You can install Manim later when you have the build tools.

## Verify Installation

After successful installation:

```bash
# Check Manim
python -c "import manim; print(manim.__version__)"

# Check AI libraries
python -c "import elevenlabs; print('ElevenLabs OK')"
python -c "import anthropic; print('Anthropic OK')"
python -c "import google.generativeai; print('Gemini OK')"
```

## Alternative: Use WSL (Windows Subsystem for Linux)

If you prefer Linux environment on Windows:

1. **Install WSL2**:
   ```powershell
   wsl --install
   ```

2. **Open Ubuntu terminal** and follow Linux installation steps:
   ```bash
   sudo apt-get update
   sudo apt-get install -y build-essential python3-dev libcairo2-dev libpango1.0-dev ffmpeg texlive-full
   cd /mnt/c/Users/YOUR_USERNAME/Desktop/projects/manim-shorts-generator
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Common Errors & Fixes

### Error: "Access is denied" (pip upgrade)
```bash
# Close all Python processes
# Open new terminal as Administrator
venv\Scripts\activate
python -m pip install --upgrade pip --force-reinstall
```

### Error: "moderngl build failed"
- **Solution**: Install Visual C++ Build Tools (Solution 1 above)
- **Workaround**: Use pre-built wheels (Solution 2 above)

### Error: "LaTeX not found"
1. Download MiKTeX: https://miktex.org/download
2. Install with "Always install packages on-the-fly"
3. Restart terminal
4. Test: `latex --version`

### Error: "FFmpeg not found"
1. Download FFmpeg: https://ffmpeg.org/download.html#build-windows
2. Extract to `C:\ffmpeg`
3. Add to PATH: `C:\ffmpeg\bin`
4. Restart terminal
5. Test: `ffmpeg -version`

## Recommended Windows Setup Path

**For best experience on Windows:**

1. ✅ Install Python 3.11 (from python.org)
2. ✅ Install Visual C++ Build Tools
3. ✅ Install MiKTeX (for LaTeX)
4. ✅ Install FFmpeg
5. ✅ Create venv and install requirements
6. ✅ Get API keys (ElevenLabs, Google, AWS)
7. ✅ Configure .env file
8. ✅ Test with `python src/orchestrator.py --dry-run --test`

## Quick Test (Without Full Install)

Want to test the concept without full Manim setup?

```bash
# Install minimal dependencies
pip install anthropic google-generativeai elevenlabs openai python-dotenv

# Test AI agents
python src/ai_agents.py

# Test problem selection
python src/problem_generator.py
```

This lets you verify the AI generation works before dealing with Manim installation.

## Still Having Issues?

1. **Check Python version**: `python --version` (should be 3.10-3.12)
2. **Check if running as Admin**: Some installations need admin rights
3. **Clear pip cache**: `pip cache purge`
4. **Try fresh venv**:
   ```bash
   deactivate
   rmdir /s /q venv
   python -m venv venv
   venv\Scripts\activate
   ```

## Alternative: Use Docker

If all else fails, use Docker:

```dockerfile
# Create Dockerfile
FROM manimcommunity/manim:stable
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
```

Then:
```bash
docker build -t manim-shorts .
docker run -v ${PWD}:/app manim-shorts python src/orchestrator.py --test
```

---

**Don't let installation issues stop you! Pick the solution that works best for your setup.** 🚀
