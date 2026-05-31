#!/bin/bash
# Generate 3 DSA videos and send to Telegram

cd ~/.openclaw/workspace/manim-generator
source venv/bin/activate

echo "Generating 3 DSA videos..."

# Generate 3 videos with low quality for speed
python3 generate_by_category.py \
  --category dsa \
  --count 3 \
  --quality ql

echo ""
echo "Videos generated! Finding output files..."

# Find generated videos
find media/videos -name "*.mp4" -mmin -10 | head -3

echo ""
echo "To send to Telegram, use these files."
