# AI FIFA System - Testing & Setup Guide

## 🎯 Quick Start Checklist

Before running the AI FIFA system, make sure you have:

- [ ] Python 3.8+ installed
- [ ] PlayStation Remote Play installed and configured
- [ ] PlayStation console (PS4/PS5) connected to Remote Play
- [ ] EA FC / FIFA game installed on PlayStation
- [ ] Windows PC (required for controller emulation)

---

## 📋 Complete Setup & Testing Guide

### Step 1: Install Python Dependencies

**What you need:** Python 3.8 or higher

**Commands:**
```bash
# Navigate to project directory
cd "d:\AI FIFA Model"

# Install all required packages
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed torch-2.0.0 opencv-python-4.8.0 mss-9.0.0 vgamepad-0.0.8 pywin32-306 pandas-2.0.0 numpy-1.24.0
```

**Time required:** 5-10 minutes (depending on internet speed)

**Troubleshooting:**
- If `pip` not found: Make sure Python is in your PATH
- If permission error: Run as administrator or use `pip install --user -r requirements.txt`
- If torch installation fails: Visit https://pytorch.org for platform-specific instructions

---

### Step 2: Set Up PlayStation Remote Play

**Before starting the code, you MUST have Remote Play running!**

#### 2.1 Install PlayStation Remote Play

1. Download from: https://www.playstation.com/remote-play/
2. Install and launch the application
3. Sign in with your PlayStation Network account

#### 2.2 Connect to Your PlayStation

1. Make sure your PS4/PS5 is turned on
2. Open PlayStation Remote Play
3. Click "Connect"
4. Wait for connection to establish

#### 2.3 Verify Connection

✅ **You should see:**
- PlayStation home screen or game running
- Smooth video streaming
- Window title contains "PS Remote Play"

❌ **If connection fails:**
- Check PlayStation is on same network
- Enable Remote Play in PlayStation settings
- Restart both PlayStation and Remote Play app

#### 2.4 Launch EA FC / FIFA

1. Navigate to EA FC on your PlayStation
2. Start a match (any mode)
3. Get to actual gameplay (on the field)
4. **Keep the Remote Play window visible** (don't minimize!)

**CRITICAL:** The AI system captures from the Remote Play window, so it must be visible on screen.

---

### Step 3: Test Individual Components

Test each component separately before running the full system.

#### Test 3.1: Screen Capture

**Purpose:** Verify the system can capture frames from Remote Play

**Prerequisites:**
- ✅ Remote Play running and visible
- ✅ EA FC gameplay visible in Remote Play window

**Command:**
```bash
python models/capture.py
```

**Expected output:**
```
============================================================
Remote Play Capture Test
============================================================

Make sure PlayStation Remote Play is running and visible!
Press Ctrl+C to stop

Initializing Remote Play capture
  Target FPS: 30
  Window name: 'PS Remote Play'
✓ Found window: 'PS Remote Play'
  Window position: (100, 100)
  Capture size: 1920x1080

Capturing frames (will capture 100 frames)...
Press Ctrl+C to stop early

Frame   1: (1080, 1920, 3) | FPS: 30.0 | Timestamp: 1704663908.123
Frame  10: (1080, 1920, 3) | FPS: 29.8 | Timestamp: 1704663908.423
...
Frame 100: (1080, 1920, 3) | FPS: 30.1 | Timestamp: 1704663911.456

============================================================
Capture Test Results
============================================================
Total frames attempted: 100
Successful captures: 100
Failed captures: 0
Total time: 3.33s
Average FPS: 30.0
Window still active: True
============================================================

✓ Capture test complete
```

**✅ Success indicators:**
- Found Remote Play window
- Captured 100 frames
- FPS around 30
- No failed captures

**❌ If it fails:**
- **"Remote Play window not found"** → Make sure Remote Play is running and visible
- **Low FPS (<20)** → Close other applications, check CPU usage
- **Failed captures** → Try restarting Remote Play

---

#### Test 3.2: Feature Extraction

**Purpose:** Verify computer vision processing works

**Command:**
```bash
python models/feature_extractor.py
```

**Expected output:**
```
============================================================
Feature Extractor Test
============================================================
Feature extractor initialized
  Target resolution: 1920x1080
  Feature vector size: 20

Extracting features from test frame...

Extracted features:
  Shape: (20,)
  Valid: True

Feature values:
  Ball position: (0.500, 0.500)
  Player position: (0.500, 0.500)
  Possession: 1.0
  Attack mode: 0.0

Statistics: {'frames_processed': 1, 'feature_vector_size': 20}

✓ Feature extraction test complete
```

**✅ Success indicators:**
- Feature vector shape is (20,)
- Valid: True
- No errors

---

#### Test 3.3: Controller Interface

**Purpose:** Verify controller inputs can be sent

**Prerequisites:**
- ✅ Remote Play running and **focused** (click on the window)

**Command:**
```bash
python models/controller.py
```

**Expected output:**
```
============================================================
Controller Interface Test
============================================================

This will test controller inputs.
Make sure Remote Play is running and focused!
Press Ctrl+C to stop

✓ Virtual gamepad initialized
Controller interface initialized
  Heartbeat interval: 8.0s

Testing all actions...
(You should see inputs in Remote Play)

Testing action 0: pass
Testing action 1: shoot
Testing action 2: dribble
Testing action 3: tackle
Testing action 4: move_forward
Testing action 5: move_backward
Testing action 6: move_left
Testing action 7: move_right
Testing action 8: sprint
Testing action 9: skill_move

Testing heartbeat mechanism...
Waiting 9 seconds to trigger heartbeat...

[Heartbeat] Sent #1 at 1704663908.12

============================================================
Test Statistics
============================================================
Actions executed: 10
Heartbeats sent: 1
Time since last input: 0.05s
============================================================

✓ Controller test complete
```

**✅ Success indicators:**
- Virtual gamepad initialized
- All 10 actions executed
- You should see player movement in Remote Play

**❌ If inputs don't work:**
- Run PowerShell/Command Prompt as **Administrator**
- Make sure Remote Play window is focused (clicked)
- Reinstall vgamepad: `pip uninstall vgamepad` then `pip install vgamepad`

---

### Step 4: Create Training Data

**You have two options:**

#### Option A: Use Sample Data (Quick Test)

Create fake data just to test the system:

```bash
python -c "import pandas as pd; import numpy as np; import os; os.makedirs('data/raw', exist_ok=True); np.random.seed(42); pd.DataFrame({'ball_x': np.random.rand(1000), 'ball_y': np.random.rand(1000), 'ball_velocity': np.random.rand(1000), 'player_x': np.random.rand(1000), 'player_y': np.random.rand(1000), 'player_stamina': np.random.rand(1000), 'player_speed': np.random.rand(1000), 'nearest_opponent_x': np.random.rand(1000), 'nearest_opponent_y': np.random.rand(1000), 'nearest_opponent_dist': np.random.rand(1000), 'opponent_pressure': np.random.rand(1000), 'nearest_teammate_x': np.random.rand(1000), 'nearest_teammate_y': np.random.rand(1000), 'nearest_teammate_dist': np.random.rand(1000), 'possession': np.random.randint(0, 2, 1000), 'attack_mode': np.random.randint(0, 2, 1000), 'distance_to_goal': np.random.rand(1000), 'angle_to_goal': np.random.rand(1000), 'set_piece_flag': np.random.randint(0, 2, 1000), 'time_remaining': np.random.rand(1000), 'action': np.random.choice(['pass', 'shoot', 'dribble', 'tackle', 'move_forward'], 1000), 'play_time': np.random.randint(1, 100, 1000)}).to_csv('data/raw/sample_gameplay.csv', index=False); print('✓ Created sample training data with 1000 rows')"
```

**Expected output:**
```
✓ Created sample training data with 1000 rows
```

**Note:** This creates random data. The AI won't play well, but you can test the system!

#### Option B: Collect Real Data (Better Results)

For real gameplay, you need to:
1. Record actual FIFA matches
2. Extract features manually or with tools
3. Label actions taken
4. Save as CSV files in `data/raw/`

**CSV format required:**
```csv
ball_x,ball_y,player_x,player_y,...,action,play_time
0.5,0.3,0.4,0.5,...,pass,120
0.6,0.4,0.5,0.6,...,shoot,125
```

---

### Step 5: Process Training Data

#### 5.1 Preprocess Data

**Command:**
```bash
python models/preprocess.py
```

**Expected output:**
```
Processing data/raw/sample_gameplay.csv...
  Rows before: 1000
  Rows after: 1000
✓ Saved to data/preprocessed/sample_gameplay.csv
```

#### 5.2 Convert to NPZ Format

**Command:**
```bash
python models/csv_to_npz.py
```

**Expected output:**
```
============================================================
CSV to NPZ Converter
============================================================
Input directory: data/preprocessed/
Output file: data/processed/training_data.npz
Label column: action

Found 1 CSV files:
  - sample_gameplay.csv

Loading sample_gameplay.csv...
  Rows: 1000, Columns: 22

Combining data...
Total samples: 1000
Total columns: 22
Columns: ['ball_x', 'ball_y', ..., 'action', 'play_time']

Auto-detected 20 feature columns

Feature columns (20):
  0: ball_x
  1: ball_y
  ...
  19: time_remaining

Extracting features...
Features shape: (1000, 20)

Extracting labels...

Label distribution:
  0 (pass): 203 (20.3%)
  1 (shoot): 198 (19.8%)
  2 (dribble): 201 (20.1%)
  3 (tackle): 199 (19.9%)
  4 (move_forward): 199 (19.9%)

Validating data...

Saving to data/processed/training_data.npz...
Verifying saved file...

============================================================
✓ SUCCESS
============================================================
Output file: data/processed/training_data.npz
Features shape: (1000, 20)
Labels shape: (1000,)
Feature vector size: 20
Number of actions: 10
Total samples: 1000
============================================================
```

**✅ Success indicators:**
- NPZ file created
- Features shape: (1000, 20)
- Labels shape: (1000,)
- No errors

---

### Step 6: Train the Model

**Command:**
```bash
python models/train.py --epochs 10 --batch_size 32
```

**Expected output:**
```
Epoch [1/10], Loss: 2.3456
Epoch [2/10], Loss: 2.1234
Epoch [3/10], Loss: 1.9876
Epoch [4/10], Loss: 1.8543
Epoch [5/10], Loss: 1.7321
Epoch [6/10], Loss: 1.6543
Epoch [7/10], Loss: 1.5876
Epoch [8/10], Loss: 1.5234
Epoch [9/10], Loss: 1.4765
Epoch [10/10], Loss: 1.4321
Model saved to models/trained_model.pt
```

**Time required:** 1-3 minutes (depending on CPU/GPU)

**✅ Success indicators:**
- Loss decreases over epochs
- Model saved successfully
- File `models/trained_model.pt` exists

**GPU acceleration (optional):**
If you have NVIDIA GPU with CUDA:
```bash
python models/train.py --epochs 10 --batch_size 32
# PyTorch will automatically use GPU if available
```

---

### Step 7: Run the Full AI System

**CRITICAL PREREQUISITES - CHECK ALL:**

- [ ] ✅ Dependencies installed (`pip install -r requirements.txt`)
- [ ] ✅ PlayStation Remote Play **running and visible**
- [ ] ✅ EA FC / FIFA **launched and in gameplay** (on the field)
- [ ] ✅ Remote Play window **not minimized**
- [ ] ✅ Model trained (`models/trained_model.pt` exists)
- [ ] ✅ Remote Play window **focused** (click on it)

**Command:**
```bash
python models/play_game.py
```

**Expected output:**
```
AI FIFA Autonomous Gameplay System
Model path: models/trained_model.pt
Model configuration: input=20, hidden=128, output=10
Device: cpu

2026-01-08 01:10:00 - INFO - ============================================================
2026-01-08 01:10:00 - INFO - AI FIFA Autonomous Gameplay System
2026-01-08 01:10:00 - INFO - ============================================================
2026-01-08 01:10:00 - INFO - Initializing components...
2026-01-08 01:10:00 - INFO - Initializing Remote Play capture
2026-01-08 01:10:00 - INFO -   Target FPS: 30
2026-01-08 01:10:00 - INFO -   Window name: 'PS Remote Play'
2026-01-08 01:10:00 - INFO - ✓ Found window: 'PS Remote Play'
2026-01-08 01:10:00 - INFO -   Window position: (100, 100)
2026-01-08 01:10:00 - INFO -   Capture size: 1920x1080
2026-01-08 01:10:00 - INFO - Feature extractor initialized
2026-01-08 01:10:00 - INFO -   Target resolution: 1920x1080
2026-01-08 01:10:00 - INFO -   Feature vector size: 20
2026-01-08 01:10:00 - INFO - ✓ Virtual gamepad initialized
2026-01-08 01:10:00 - INFO - Controller interface initialized
2026-01-08 01:10:00 - INFO -   Heartbeat interval: 8.0s
2026-01-08 01:10:00 - INFO - ✓ Model loaded from models/trained_model.pt
2026-01-08 01:10:00 - INFO - ✓ All systems initialized
2026-01-08 01:10:00 - INFO - ✓ Model device: cpu
2026-01-08 01:10:00 - INFO - ============================================================
2026-01-08 01:10:00 - INFO - Starting gameplay loop...
2026-01-08 01:10:00 - INFO - Press Ctrl+C to stop
2026-01-08 01:10:00 - INFO - ============================================================
2026-01-08 01:10:01 - INFO - Frame    30 | FPS: 29.8 | Action: 0 (pass        ) | Conf: 0.85
2026-01-08 01:10:02 - INFO - Frame    60 | FPS: 30.1 | Action: 2 (dribble     ) | Conf: 0.72
2026-01-08 01:10:03 - INFO - Frame    90 | FPS: 29.9 | Action: 1 (shoot       ) | Conf: 0.91
2026-01-08 01:10:04 - INFO - Frame   120 | FPS: 30.0 | Action: 4 (move_forward) | Conf: 0.68
2026-01-08 01:10:05 - INFO - Frame   150 | FPS: 30.2 | Action: 0 (pass        ) | Conf: 0.79
2026-01-08 01:10:08 - INFO - [Heartbeat] Sent #1 at 1704663908.12
...
```

**What you should see:**
1. **In console:** Frame updates every second with FPS and actions
2. **In Remote Play:** Player moving, passing, shooting (controlled by AI)
3. **Heartbeat messages:** Every 8 seconds to prevent idle

**To stop:** Press `Ctrl+C`

**Logs saved to:** `gameplay.log`

---

### Step 8: Review Results

After stopping (Ctrl+C), you'll see statistics:

```
============================================================
Gameplay Session Summary
============================================================
Total frames: 1500
Total time: 50.2s
Average FPS: 29.9

Action Distribution:
  0 (pass        ):   320 ( 21.3%)
  1 (shoot       ):   285 ( 19.0%)
  2 (dribble     ):   298 ( 19.9%)
  3 (tackle      ):   142 (  9.5%)
  4 (move_forward):   255 ( 17.0%)
  5 (move_backward):   45 (  3.0%)
  6 (move_left   ):    52 (  3.5%)
  7 (move_right  ):    48 (  3.2%)
  8 (sprint      ):    35 (  2.3%)
  9 (skill_move  ):    20 (  1.3%)

Controller Statistics:
  Actions executed: 1500
  Heartbeats sent: 6

============================================================
✓ Gameplay session ended
============================================================
```

**Check `gameplay.log` for detailed logs:**
```bash
notepad gameplay.log
```

---

## 🔍 Troubleshooting Guide

### Problem: "Remote Play window not found"

**Symptoms:**
```
ERROR: Remote Play window not found: 'PS Remote Play'
Make sure PlayStation Remote Play is running and visible.
```

**Solutions:**
1. ✅ Start PlayStation Remote Play
2. ✅ Make sure window is visible (not minimized)
3. ✅ Check window title contains "PS Remote Play"
4. ✅ Try restarting Remote Play

---

### Problem: "Model file not found"

**Symptoms:**
```
ERROR: Model file not found: models/trained_model.pt
Please train a model first using train.py
```

**Solutions:**
1. Train a model: `python models/train.py --epochs 10`
2. Check file exists: `dir models\trained_model.pt`
3. Verify training completed successfully

---

### Problem: Controller inputs not working

**Symptoms:**
- System runs but player doesn't move in game
- No visible controller inputs

**Solutions:**
1. ✅ Run Command Prompt/PowerShell as **Administrator**
2. ✅ Click on Remote Play window to focus it
3. ✅ Reinstall vgamepad:
   ```bash
   pip uninstall vgamepad
   pip install vgamepad
   ```
4. ✅ Check if virtual controller appears in Windows Game Controllers:
   - Press `Win+R`
   - Type `joy.cpl`
   - Look for "Xbox 360 Controller"

---

### Problem: Low FPS / Laggy capture

**Symptoms:**
```
Frame    30 | FPS: 15.2 | ...
```

**Solutions:**
1. Close other applications
2. Check CPU usage (Task Manager)
3. Use GPU if available:
   ```bash
   python models/play_game.py --device cuda
   ```
4. Reduce capture resolution in `models/capture.py`

---

### Problem: "vgamepad not found"

**Symptoms:**
```
ERROR: vgamepad not installed. Install with: pip install vgamepad
```

**Solutions:**
```bash
pip install vgamepad
```

If that fails:
```bash
pip install --upgrade pip
pip install vgamepad
```

---

### Problem: Heartbeat not preventing idle

**Symptoms:**
- Game switches to AI control after 8-10 seconds
- Player stops responding

**Solutions:**
1. Check heartbeat is being sent (look for `[Heartbeat]` in logs)
2. Adjust interval in `models/controller.py`:
   ```python
   controller = PlayStationController(heartbeat_interval=5.0)  # Try 5 seconds
   ```
3. Make sure Remote Play window stays focused

---

## 📊 Performance Expectations

### Normal Performance:
- **FPS:** 28-32 (target 30)
- **Frame capture latency:** <20ms
- **Model inference:** <10ms (GPU) / <30ms (CPU)
- **Total loop time:** ~33ms (30 FPS)

### If performance is poor:
- **FPS < 20:** Close other apps, check CPU
- **High latency:** Use GPU, reduce resolution
- **Stuttering:** Check network (Remote Play connection)

---

## ✅ Quick Test Checklist

Use this checklist before running the full system:

```
□ Python 3.8+ installed
□ Dependencies installed (pip install -r requirements.txt)
□ PlayStation Remote Play running
□ PlayStation console connected
□ EA FC / FIFA launched and in gameplay
□ Remote Play window visible (not minimized)
□ Training data created (sample or real)
□ Data preprocessed (preprocess.py)
□ Data converted to NPZ (csv_to_npz.py)
□ Model trained (train.py)
□ Model file exists (models/trained_model.pt)
□ Individual components tested (capture, controller)
□ Remote Play window focused
□ Ready to run: python models/play_game.py
```

---

## 🎯 Expected Behavior

### What the AI will do:
- ✅ Capture frames at 30 FPS
- ✅ Extract features from each frame
- ✅ Make decisions based on neural network
- ✅ Send controller inputs continuously
- ✅ Send heartbeat every 8 seconds
- ✅ Log all actions and statistics

### What you'll see in Remote Play:
- Player moving around
- Passing, shooting, dribbling
- Continuous gameplay (no idle periods)

### With sample data:
- ⚠️ Actions will be somewhat random (trained on fake data)
- ✅ But system will work and demonstrate functionality

### With real data:
- ✅ Intelligent gameplay
- ✅ Context-aware decisions
- ✅ Improves with more training

---

## 📝 Next Steps After Testing

1. **Collect real gameplay data**
   - Record actual FIFA matches
   - Extract features and labels
   - Build training dataset

2. **Improve computer vision**
   - Tune HSV color ranges
   - Test ball/player detection accuracy
   - Add more sophisticated detection

3. **Train better model**
   - More epochs
   - Larger dataset
   - Experiment with architecture

4. **Monitor and optimize**
   - Check gameplay.log
   - Analyze action distribution
   - Tune hyperparameters

---

## 🆘 Getting Help

If you encounter issues:

1. **Check logs:** `gameplay.log` has detailed error messages
2. **Test components individually:** Run each test from Step 3
3. **Verify prerequisites:** Use the checklist above
4. **Check dependencies:** `pip list` to see installed packages

---

**Last Updated:** 2026-01-08  
**System Status:** Ready for testing  
**Estimated setup time:** 15-20 minutes
