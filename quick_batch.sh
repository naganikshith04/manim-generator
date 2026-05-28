#!/bin/bash
# Quick batch render 5 videos

problems=("prob_001" "algebra_001" "phys_001" "num_001" "combinatorics_001")

for pid in "${problems[@]}"; do
    echo "==================================================================="
    echo "Generating: $pid"
    echo "==================================================================="
    
    # Use simple template
    ./venv/Scripts/python.exe -m manim -ql test_manim_voiceover.py QuickTest 2>&1 | tail -5
    
    echo ""
done

echo "Done!"
