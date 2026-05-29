# YouTube Channel Branding Setup Guide

**For:** Manim Math Shorts Generator
**Date:** May 29, 2026

---

## 📺 Channel Branding Overview

YouTube channel branding consists of three main visual elements:
1. **Channel Icon/Logo** (Profile Picture)
2. **Channel Banner** (Cover Image)
3. **Channel Name** & Description

**Important:** YouTube API doesn't support uploading channel art programmatically. You must set these up manually through YouTube Studio.

---

## 🎨 Step-by-Step Setup

### 1. Access YouTube Studio

Go to: **https://studio.youtube.com/**

Or click: **Your Channel** → **Customize Channel**

---

### 2. Channel Icon (Logo)

**Specifications:**
- **Size:** 800 x 800 pixels (minimum 98 x 98)
- **Format:** JPG, GIF, BMP, or PNG
- **Max file size:** 4 MB
- **Displays as:** Circular crop

**Design Recommendations for Math Channel:**
- Mathematical symbols (π, ∞, √, ∫)
- Geometric shapes
- Clean, simple design
- High contrast colors
- Readable at small sizes

**Suggested Names/Themes:**
- "Math Shorts Daily"
- "Manim Mathematics"
- "Quick Math Visuals"
- "Geometry Genius"
- "[YourName] Math"

**How to Upload:**
1. Click your profile picture in YouTube Studio
2. Select "Your Channel"
3. Click "CUSTOMIZE CHANNEL"
4. Click the camera icon on your profile picture
5. Upload your logo

---

### 3. Channel Banner

**Specifications:**
- **Recommended size:** 2560 x 1440 pixels
- **Minimum size:** 2048 x 1152 pixels
- **Max file size:** 6 MB
- **Format:** JPG or PNG
- **Safe area (always visible):** 1546 x 423 pixels (center)

**Important Display Areas:**
```
┌─────────────────────────────────────────────────┐
│              2560 x 1440 (Full size)            │
│  ┌───────────────────────────────────────────┐  │
│  │    2560 x 423 (TV display area)           │  │
│  │  ┌─────────────────────────────────────┐  │  │
│  │  │  1546 x 423 (Safe area - all)     │  │  │
│  │  │     Always visible on all devices  │  │  │
│  │  │                                    │  │  │
│  │  └─────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

**Design Elements to Include:**
- Channel name/brand
- Tagline: "Daily Math Problems Visualized"
- Upload schedule: "New Shorts Every Day"
- Mathematical patterns/designs
- Clean, professional look

**How to Upload:**
1. Go to "Customize Channel"
2. Click "Branding" tab
3. Click "UPLOAD" under "Banner image"
4. Select your banner file
5. Adjust crop if needed
6. Click "Done"

---

### 4. Channel Name & Description

**Access:** YouTube Studio → Settings → Channel → Basic Info

**Suggested Channel Names:**
- Manim Math Shorts
- Daily Math Visuals
- Math Problems Animated
- Geometry & Beyond
- Quick Math Solutions

**Description Template:**
```
🎓 Daily math problems brought to life with stunning animations!

📚 Topics covered:
• Geometry
• Algebra  
• Probability
• Number Theory
• Logic Puzzles
• Combinatorics

🎬 Powered by Manim
✨ New problem every day
🧮 Learn math visually

Subscribe for your daily dose of mathematical beauty! 📐✨

#MathShorts #ManimAnimations #Mathematics #Education
```

**How to Update:**
1. Go to YouTube Studio
2. Settings → Channel → Basic Info
3. Edit "Name" and "Description"
4. Click "PUBLISH"

---

### 5. Channel Keywords

**Access:** YouTube Studio → Settings → Channel → Basic Info

**Recommended Keywords:**
```
math, mathematics, manim, animations, geometry, algebra, 
problem solving, education, learning, visual learning, 
math shorts, educational content, math tutorials, 
animated math, mathematics explained
```

---

### 6. Channel Links

**Add Social/Website Links:**

1. Go to "Customize Channel" → "Basic Info"
2. Scroll to "Links"
3. Add relevant links:
   - Website
   - Twitter/X
   - Discord
   - GitHub (if sharing code)

---

## 🎨 Design Tools & Resources

### Free Design Tools:
1. **Canva** (https://canva.com)
   - Pre-made YouTube templates
   - Easy drag-and-drop
   - Free tier available

2. **Figma** (https://figma.com)
   - Professional design tool
   - Free for personal use

3. **GIMP** (https://gimp.org)
   - Free Photoshop alternative
   - Advanced features

### Template Resources:
- Canva YouTube templates
- Freepik YouTube banners
- Placeit YouTube mockups

### Color Palette Suggestions:
**For Math Channel:**
- **Primary:** Dark blue (#1a237e)
- **Accent:** Bright orange (#ff6f00)
- **Background:** White or light gray
- **Text:** Black or dark gray

**Alternative (Modern):**
- **Primary:** Deep purple (#5e35b1)
- **Accent:** Cyan (#00bcd4)
- **Background:** Dark mode (#121212)
- **Text:** White

---

## 📱 Branding Checklist

- [ ] Choose channel name
- [ ] Design channel icon/logo (800x800)
- [ ] Create channel banner (2560x1440)
- [ ] Write channel description
- [ ] Add channel keywords
- [ ] Upload icon to YouTube Studio
- [ ] Upload banner to YouTube Studio
- [ ] Set channel description
- [ ] Add channel links (optional)
- [ ] Enable channel customization
- [ ] Preview on mobile and desktop

---

## 🚀 After Setup

### Update Video Descriptions

Once your channel is set up, add channel branding to video descriptions:

```python
# In src/youtube_uploader.py
description = f"""{problem['hook']}

{problem['problem_statement']}

Solution:
{problem['answer']}

---

🎓 Subscribe to [Channel Name] for daily math challenges!
📺 More shorts: youtube.com/@YourChannelHandle
💡 Comment your solution below!

#Shorts #MathShorts #Mathematics #Manim #Education

---
Problem ID: {problem['id']}
Category: {problem['category'].title()}
"""
```

---

## 📊 Best Practices

1. **Consistency:** Use same colors/style across all branding
2. **Readability:** Text must be readable at all sizes
3. **Simplicity:** Don't overcrowd designs
4. **Mobile-First:** Most Shorts viewers on mobile
5. **Professional:** Clean, polished look builds trust
6. **Brand Identity:** Memorable and unique

---

## 🎯 Next Steps

1. **Manual Setup:** Go to YouTube Studio and upload your branding
2. **Update Code:** Add channel info to video descriptions
3. **Test Upload:** Upload a new video with updated descriptions
4. **Verify:** Check how it looks on mobile and desktop

---

**Note:** The YouTube Data API v3 does NOT support programmatic upload of channel art. These must be set manually through YouTube Studio interface.

For questions or issues, refer to:
- YouTube Help: https://support.google.com/youtube/
- YouTube Branding: https://support.google.com/youtube/answer/2972003

---

**End of Guide**
*Last Updated: May 29, 2026*
