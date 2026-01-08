# AI FIFA - Quick Start Card

## 🚀 Before You Start (Prerequisites)

### Must Have Running:
1. ✅ **PlayStation Remote Play** - Running and visible
2. ✅ **EA FC / FIFA** - Launched and in gameplay (on the field)
3. ✅ **Remote Play Window** - Not minimized, visible on screen

### Must Have Installed:
```bash
pip install -r requirements.txt
```

---

## ⚡ Quick Test (5 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Test Screen Capture
```bash
python models/capture.py
```
**Expected:** Should find Remote Play window and capture 100 frames

### 3. Create Sample Data
```bash
python -c "import pandas as pd, numpy as np, os; os.makedirs('data/raw', exist_ok=True); pd.DataFrame({'ball_x': np.random.rand(1000), 'ball_y': np.random.rand(1000), 'player_x': np.random.rand(1000), 'player_y': np.random.rand(1000), 'action': np.random.choice(['pass', 'shoot', 'dribble'], 1000), 'play_time': np.random.randint(1, 100, 1000)}).to_csv('data/raw/sample.csv', index=False)"
```

### 4. Process Data
```bash
python models/preprocess.py
python models/csv_to_npz.py
```

### 5. Train Model (Quick)
```bash
python models/train.py --epochs 5
```

### 6. Run AI System
```bash
python models/play_game.py
```

**Press Ctrl+C to stop**

---

## 📋 Pre-Flight Checklist

Before running `python models/play_game.py`:

```
□ Remote Play is running
□ EA FC is launched and in gameplay
□ Remote Play window is visible (not minimized)
□ Remote Play window is focused (clicked on)
□ Model file exists (models/trained_model.pt)
□ Dependencies installed
```

---

## 🔧 Common Commands

### Test Individual Components
```bash
# Test screen capture
python models/capture.py

# Test feature extraction
python models/feature_extractor.py

# Test controller
python models/controller.py
```

### Data Pipeline
```bash
# Preprocess CSV files
python models/preprocess.py

# Convert to NPZ
python models/csv_to_npz.py

# Train model
python models/train.py --epochs 10

# Run gameplay
python models/play_game.py
```

### With GPU (if available)
```bash
python models/play_game.py --device cuda
```

---

## ⚠️ Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Remote Play window not found" | Start Remote Play, make sure visible |
| "Model file not found" | Run `python models/train.py --epochs 5` |
| Controller not working | Run as Administrator, focus Remote Play |
| Low FPS | Close other apps, use `--device cuda` |
| vgamepad error | `pip install vgamepad` |

---

## 📊 What to Expect

### Console Output:
```
Frame    30 | FPS: 29.8 | Action: 0 (pass) | Conf: 0.85
Frame    60 | FPS: 30.1 | Action: 2 (dribble) | Conf: 0.72
[Heartbeat] Sent #1 at 1704663908.12
```

### In Remote Play:
- Player moving
- Passing, shooting, dribbling
- Continuous gameplay (no idle)

### Logs:
- Console: Real-time updates
- File: `gameplay.log`

---

## 🎯 File Locations

```
d:\AI FIFA Model\
├── models/
│   ├── play_game.py          ← Main script
│   ├── train.py              ← Training
│   ├── capture.py            ← Screen capture test
│   ├── controller.py         ← Controller test
│   └── trained_model.pt      ← Trained model (after training)
├── data/
│   ├── raw/                  ← Put CSV files here
│   ├── preprocessed/         ← Cleaned CSV
│   └── processed/            ← NPZ files
├── gameplay.log              ← Detailed logs
├── TESTING_GUIDE.md          ← Full testing guide
└── README.md                 ← Documentation
```

---

## 🆘 Need Help?

1. Check `TESTING_GUIDE.md` for detailed instructions
2. Check `gameplay.log` for error messages
3. Run individual component tests
4. Verify all prerequisites are met

---

**Quick Start Time:** ~10 minutes  
**Full Setup Time:** ~20 minutes
