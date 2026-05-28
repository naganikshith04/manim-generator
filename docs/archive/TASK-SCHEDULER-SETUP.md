# Windows Task Scheduler Setup Guide

## Automated Daily Video Generation at 9 AM

Follow these steps to set up automated daily video generation and upload:

---

## Step 1: Open Task Scheduler

1. Press `Win + R` to open Run dialog
2. Type: `taskschd.msc`
3. Press Enter

---

## Step 2: Create a New Task

1. In Task Scheduler, click **"Create Basic Task"** in the right panel
2. Or click **Actions** → **Create Basic Task**

---

## Step 3: Configure Task Details

### General Tab Settings:
- **Name**: `Manim Video Generator - Daily 9 AM`
- **Description**: `Automatically generate and upload educational videos daily at 9 AM`
- **Security Options**:
  - Select: "Run whether user is logged on or not"
  - Check: "Run with highest privileges"
  - Configure for: Windows 10/11

---

## Step 4: Set Trigger (Schedule)

1. Click **Triggers** tab → **New**
2. Configure:
   - **Begin the task**: On a schedule
   - **Settings**: Daily
   - **Start**: (Today's date)
   - **Start time**: `09:00:00` (9:00 AM)
   - **Recur every**: 1 days
   - **Enabled**: ✓ Checked

3. Click **OK**

---

## Step 5: Set Action (What to Run)

1. Click **Actions** tab → **New**
2. Configure:
   - **Action**: Start a program
   - **Program/script**: `C:\Users\nagan\OneDrive\Desktop\projects\manim-generator\run_daily_automation.bat`
   - **Start in**: `C:\Users\nagan\OneDrive\Desktop\projects\manim-generator`

3. Click **OK**

---

## Step 6: Configure Conditions

1. Click **Conditions** tab
2. Configure:
   - **Power**:
     - ✓ Start the task only if the computer is on AC power
     - ✗ Stop if the computer switches to battery power
     - ✓ Wake the computer to run this task
   
   - **Network**:
     - ✓ Start only if the following network connection is available
     - Select: "Any connection"

---

## Step 7: Configure Settings

1. Click **Settings** tab
2. Configure:
   - ✓ Allow task to be run on demand
   - ✓ Run task as soon as possible after a scheduled start is missed
   - ✗ Stop the task if it runs longer than: (uncheck, or set to 3 hours)
   - ✓ If the task fails, restart every: 10 minutes
   - Attempt to restart up to: 3 times

---

## Step 8: Save and Test

1. Click **OK** to save the task
2. Enter your Windows password if prompted
3. Find the task in the Task Scheduler Library
4. Right-click → **Run** to test immediately
5. Check the **History** tab for execution logs

---

## Verification

### Check if Task is Scheduled:
1. Open Task Scheduler
2. Go to **Task Scheduler Library**
3. Find: "Manim Video Generator - Daily 9 AM"
4. Status should be: **Ready**
5. Next Run Time should show: Tomorrow at 9:00 AM

### Test the Task:
1. Right-click the task → **Run**
2. Watch the **Status** column change to "Running"
3. Check output in: `logs/automation_run_*.json`
4. Check generated scripts in: `output/scripts/`

---

## Monitoring

### View Logs:
- **Task Scheduler logs**: Task Scheduler → History tab
- **Automation logs**: `logs/automation_run_YYYYMMDD_HHMMSS.json`
- **Python logs**: `manim_shorts.log`

### Check Output:
- **Generated scripts**: `output/scripts/`
- **Rendered videos** (if enabled): `output/videos/`
- **Audio files**: `output/audio/`

---

## Troubleshooting

### Task doesn't run at scheduled time:
1. Check if computer is on at 9 AM
2. Verify "Wake the computer to run this task" is checked
3. Check Windows Event Viewer for errors

### Task runs but fails:
1. Check `logs/automation_run_*.json` for error details
2. Verify Python is in PATH
3. Test running `run_daily_automation.bat` manually
4. Check API credentials in environment variables

### YouTube upload fails:
1. Verify `client_secrets.json` exists
2. Run authentication: `python src/youtube_uploader.py`
3. Check upload logs in automation output

### Videos not being rendered:
- The default setup generates scripts only (fast, ~15 min)
- To enable rendering: Edit `daily_math.py` and `daily_physics.py`
- Remove `--no-render` flag from the generate_supervised.py commands
- Note: Rendering takes 2-3 hours for 20 videos

---

## Manual Testing

### Test Script Generation Only:
```cmd
cd C:\Users\nagan\OneDrive\Desktop\projects\manim-generator
python daily_all.py
```

### Test Full Automation (with upload):
```cmd
cd C:\Users\nagan\OneDrive\Desktop\projects\manim-generator
python daily_generate_and_upload.py
```

### Test Batch File:
```cmd
cd C:\Users\nagan\OneDrive\Desktop\projects\manim-generator
run_daily_automation.bat
```

---

## Expected Timeline

**Daily at 9:00 AM:**
1. Task Scheduler wakes computer (if asleep)
2. Runs `run_daily_automation.bat`
3. Executes `daily_generate_and_upload.py`
4. Generates Math videos (~8 min)
5. Generates Physics videos (~8 min)
6. Checks for rendered videos
7. Uploads to YouTube (if videos exist)
8. Saves logs to `logs/` folder
9. **Total time**: 15-20 minutes (scripts only)

---

## Optional: Email Notifications

To get email notifications on success/failure:

1. Use Task Scheduler's "Send an email" action (deprecated in newer Windows)
2. Or add email notification to Python script using SMTP
3. Or use third-party monitoring service

---

## Disable/Pause Automation

### Temporarily disable:
1. Open Task Scheduler
2. Find the task
3. Right-click → **Disable**

### Re-enable:
1. Right-click → **Enable**

### Delete task:
1. Right-click → **Delete**

---

## Current Configuration

- **Schedule**: Daily at 9:00 AM (Asia/Singapore timezone)
- **Generation**: Math (10 videos) + Physics (10 videos)
- **Mode**: Script generation only (no rendering)
- **Upload**: Uploads existing rendered videos (if any)
- **Logs**: Saved to `logs/automation_run_*.json`

---

## Next Steps After Setup

1. ✅ Set up the Task Scheduler using steps above
2. Test run manually to verify it works
3. Let it run for a few days to ensure stability
4. Review generated scripts in `output/scripts/`
5. If satisfied, enable video rendering (optional)
6. Set up YouTube API for automatic uploads (optional)

---

## Support

For issues:
- Check logs in `logs/` folder
- Review Python error messages
- Test components individually
- Verify API credentials are valid