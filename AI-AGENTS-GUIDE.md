# AI Agents Guide 🤖

## Overview

The Manim Shorts Generator uses **multiple specialized AI agents** for different tasks, each optimized for specific content generation:

### 🎯 Agent Specializations

| Task | Recommended Model | Why? |
|------|------------------|------|
| **Manim Code Generation** | Claude 3.5 Sonnet (Bedrock) | Best at understanding complex code requirements, generating production-ready Python |
| **Narration Scripts** | Gemini 1.5 Flash | Fast, creative, excellent at conversational writing, cost-effective |

## Configuration

### Default Setup (.env)

```env
# Enable AI generation
USE_AI_GENERATION=true

# Manim code generator (Claude 3.5 Sonnet via Bedrock)
MANIM_CODE_AGENT=claude_bedrock
ANTHROPIC_API_KEY=your_key_here  # Only if using direct Anthropic API
AWS_REGION=us-east-1

# Narration script generator (Gemini 1.5 Flash)
NARRATION_AGENT=gemini
GOOGLE_API_KEY=your_google_api_key_here
```

## Available Agents

### 1. Claude (Direct API)
```env
MANIM_CODE_AGENT=claude
NARRATION_AGENT=claude
ANTHROPIC_API_KEY=your_key_here
```
- **Model**: claude-3-5-sonnet-20241022
- **Cost**: $3 per million input tokens, $15 per million output tokens
- **Best for**: High-quality code generation

### 2. Claude (AWS Bedrock)
```env
MANIM_CODE_AGENT=claude_bedrock
NARRATION_AGENT=claude_bedrock
AWS_REGION=us-east-1
# Requires: aws configure (AWS credentials set up)
```
- **Model**: anthropic.claude-3-5-sonnet-20241022-v2:0
- **Cost**: Similar to direct API, may have volume discounts
- **Best for**: Production environments, enterprise use
- **Setup**: `aws configure` to set credentials

### 3. Gemini Flash
```env
MANIM_CODE_AGENT=gemini
NARRATION_AGENT=gemini
GOOGLE_API_KEY=your_key_here
```
- **Model**: gemini-1.5-flash
- **Cost**: Very affordable (~$0.075/$0.30 per million tokens)
- **Best for**: Fast, creative text generation, cost-effective

## Recommended Combinations

### 🏆 Best Quality (Recommended)
```env
MANIM_CODE_AGENT=claude_bedrock  # Claude for complex code
NARRATION_AGENT=gemini           # Gemini for creative scripts
```
- **Monthly Cost**: ~$10-20 for 300 videos
- **Quality**: Excellent
- **Speed**: Moderate

### 💰 Most Cost-Effective
```env
MANIM_CODE_AGENT=gemini
NARRATION_AGENT=gemini
```
- **Monthly Cost**: ~$5-10 for 300 videos
- **Quality**: Good
- **Speed**: Fast

### 🚀 Premium (All Claude)
```env
MANIM_CODE_AGENT=claude_bedrock
NARRATION_AGENT=claude_bedrock
```
- **Monthly Cost**: ~$20-30 for 300 videos
- **Quality**: Excellent
- **Speed**: Moderate

## Setup Instructions

### Option 1: Claude via Bedrock (Recommended)

1. **Install AWS CLI**:
   ```bash
   pip install awscli
   ```

2. **Configure AWS credentials**:
   ```bash
   aws configure
   # Enter: Access Key, Secret Key, Region (us-east-1), Output format (json)
   ```

3. **Enable Bedrock Access**:
   - Go to AWS Console → Bedrock
   - Request model access for Claude 3.5 Sonnet
   - Wait for approval (usually instant)

4. **Set in .env**:
   ```env
   MANIM_CODE_AGENT=claude_bedrock
   AWS_REGION=us-east-1
   ```

### Option 2: Gemini Flash

1. **Get API Key**:
   - Go to https://makersuite.google.com/app/apikey
   - Create new API key

2. **Set in .env**:
   ```env
   NARRATION_AGENT=gemini
   GOOGLE_API_KEY=your_api_key_here
   ```

### Option 3: Claude Direct API

1. **Get API Key**:
   - Go to https://console.anthropic.com/
   - Create new API key

2. **Set in .env**:
   ```env
   MANIM_CODE_AGENT=claude
   ANTHROPIC_API_KEY=your_api_key_here
   ```

## How It Works

### Workflow with AI Agents

```
┌─────────────────────────────────────────────────────────┐
│  1. Select Problem from Database                        │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  2. AI Narration Generator (Gemini Flash)               │
│     - Generates engaging 30-60 second script            │
│     - Conversational, enthusiastic tone                 │
│     - Hook → Setup → Solution → Reveal                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  3. Voice Synthesis (ElevenLabs/OpenAI)                 │
│     - Converts script to natural speech                 │
│     - High-quality audio output                         │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  4. AI Manim Code Generator (Claude Bedrock)            │
│     - Generates complete Python animation code          │
│     - Category-specific visualizations                  │
│     - Syncs with audio timing                           │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  5. Render Video (Manim)                                │
│     - Executes generated Python code                    │
│     - Creates MP4 video with audio                      │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  6. Upload to YouTube                                   │
│     - Automated upload with metadata                    │
│     - Published as YouTube Short                        │
└─────────────────────────────────────────────────────────┘
```

## Testing AI Agents

```bash
# Test AI agents
python src/ai_agents.py

# This will:
# 1. Select a random problem
# 2. Generate narration with Gemini
# 3. Generate Manim code with Claude Bedrock
# 4. Show sample outputs
```

## Cost Estimates

### Per Video Costs (with AI)

| Component | Service | Cost/Video |
|-----------|---------|------------|
| Narration Script | Gemini Flash | ~$0.001 |
| Manim Code | Claude Bedrock | ~$0.02 |
| Voice Synthesis | ElevenLabs | ~$0.017 |
| **Total** | | **~$0.038** |

### Monthly Costs (300 videos)

| Configuration | Monthly Cost |
|--------------|--------------|
| Gemini + ElevenLabs | $6/month |
| Claude Bedrock + Gemini + ElevenLabs | $11/month |
| Claude (both) + ElevenLabs | $16/month |

*Rendering is free (local compute)*

## Advantages of AI Agents

### ✅ Dynamic Content
- Each video is **uniquely generated**
- No repetitive templates
- Fresh animations every time

### ✅ Scalability
- Add problems without writing scripts
- AI generates appropriate content
- Handles any problem category

### ✅ Quality Control
- Claude excels at complex code
- Gemini creates engaging narratives
- Best-in-class for each task

### ✅ Flexibility
- Easy to switch models
- Can disable AI and use templates
- Mix and match as needed

## Disable AI Generation

If you prefer template-based generation:

```env
USE_AI_GENERATION=false
```

This will use the original `script_builder.py` templates instead.

## Troubleshooting

### "AI agents not available"
- Install dependencies: `pip install anthropic google-generativeai boto3`
- Check API keys in `.env`
- Verify AWS credentials: `aws sts get-caller-identity`

### "Bedrock model access denied"
- Go to AWS Console → Bedrock
- Request model access for Claude 3.5 Sonnet
- Wait for approval (usually instant)

### "Quota exceeded"
- Check API usage limits
- Consider upgrading plan
- Switch to alternative model

## Best Practices

1. **Start with recommended setup**: Claude Bedrock + Gemini
2. **Monitor costs**: Check API usage regularly
3. **Test outputs**: Review first few videos for quality
4. **Adjust prompts**: Modify in `ai_agents.py` if needed
5. **Keep backups**: Save good generated scripts

---

**The AI agents make your content truly unique and scalable! 🚀**
