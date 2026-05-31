#!/bin/bash
# WSL/Linux setup for manim-generator

echo "Installing system dependencies for Manim..."
sudo apt-get update
sudo apt-get install -y \
    libcairo2-dev \
    libpango1.0-dev \
    pkg-config \
    python3-dev \
    ffmpeg \
    texlive texlive-latex-extra

echo "Creating Python virtual environment..."
cd ~/.openclaw/workspace/manim-generator
python3 -m venv venv_linux
source venv_linux/bin/activate

echo "Installing Python packages..."
pip install --upgrade pip
pip install manim manim-dsa manim-voiceover edge-tts
pip install google-api-python-client google-auth-oauthlib
pip install anthropic

echo "✓ Setup complete!"
echo ""
echo "To activate venv:"
echo "  source ~/.openclaw/workspace/manim-generator/venv_linux/bin/activate"
echo ""
echo "Test manim:"
echo "  manim --version"
