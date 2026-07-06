"""
Configuration settings for Manim Shorts Generator
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
SCRIPTS_DIR = OUTPUT_DIR / "scripts"
AUDIO_DIR = OUTPUT_DIR / "audio"
VIDEOS_DIR = OUTPUT_DIR / "videos"
TEMPLATES_DIR = PROJECT_ROOT / "templates"

# API Keys (store in .env file)
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
YOUTUBE_CLIENT_SECRETS = os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secrets.json")

# Instagram settings (Meta Graph API)
INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
INSTAGRAM_USER_ID      = os.getenv("INSTAGRAM_USER_ID", "")

# TikTok settings (Content Posting API v2)
TIKTOK_ACCESS_TOKEN   = os.getenv("TIKTOK_ACCESS_TOKEN", "")
TIKTOK_REFRESH_TOKEN  = os.getenv("TIKTOK_REFRESH_TOKEN", "")
TIKTOK_CLIENT_KEY     = os.getenv("TIKTOK_CLIENT_KEY", "")
TIKTOK_CLIENT_SECRET  = os.getenv("TIKTOK_CLIENT_SECRET", "")

# AI Agents Configuration
USE_AI_GENERATION = os.getenv("USE_AI_GENERATION", "true").lower() == "true"
MANIM_CODE_AGENT = os.getenv("MANIM_CODE_AGENT", "claude_bedrock")  # claude, claude_bedrock, gemini, together
NARRATION_AGENT = os.getenv("NARRATION_AGENT", "together")  # claude, claude_bedrock, gemini, together
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-5-20250929-v1:0")

# Voice settings
VOICE_SERVICE = os.getenv("VOICE_SERVICE", "elevenlabs")  # "elevenlabs", "openai", or "google"
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")  # Default: Sarah
OPENAI_VOICE = os.getenv("OPENAI_VOICE", "alloy")  # alloy, echo, fable, onyx, nova, shimmer

# Video settings
VIDEO_QUALITY = "high"  # "low", "medium", "high", "ultra"
VIDEO_FORMAT = "mp4"
FRAME_RATE = 60
RESOLUTION = "1080x1920"  # Vertical format for YouTube Shorts
BACKGROUND_COLOR = "#0f0f0f"

# Manim settings
MANIM_QUALITY = "-qh"  # -ql (low), -qm (medium), -qh (high), -qk (4k)

# Content settings
DAILY_VIDEO_COUNT = 10
PROBLEM_CATEGORIES = [
    "geometry",
    "probability",
    "number_theory",
    "algebra",
    "logic_puzzles",
    "combinatorics"
]

# YouTube settings
YOUTUBE_CATEGORY_ID = "27"  # Education category
YOUTUBE_PRIVACY_STATUS = "public"  # "public", "private", or "unlisted"
YOUTUBE_TAGS = [
    "math",
    "mathematics",
    "problem solving",
    "math shorts",
    "education",
    "manim",
    "visualization"
]

# Scheduling
SCHEDULE_TIME = "09:00"  # Run at 9 AM daily
TIMEZONE = "Asia/Singapore"

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = PROJECT_ROOT / "manim_shorts.log"
