# AI FIFA / EA FC Autonomous Playing System

An AI-powered system that autonomously plays EA SPORTS FIFA / EA FC on PlayStation using computer vision, machine learning, and controller automation.

## 🎯 System Overview

This system captures live gameplay from PlayStation Remote Play, analyzes frames in real-time, makes tactical decisions using a trained neural network, and sends controller inputs back to the game - creating a fully autonomous gameplay loop.

### Architecture

```
PlayStation Remote Play → Frame Capture → Feature Extraction → AI Decision → Controller Input → PlayStation
         ↑                                                                                            ↓
         └────────────────────────────────────────────────────────────────────────────────────────────┘
                                      (Continuous Feedback Loop)
```

## 📁 Project Structure

```
AI FIFA Model/
├── models/
│   ├── train.py              # PyTorch training pipeline
│   ├── preprocess.py         # CSV data cleaning
│   ├── csv_to_npz.py         # Convert CSV to NPZ format
│   ├── play_game.py          # Main gameplay loop
│   ├── feature_schema.py     # Feature vector definition
│   ├── capture.py            # Screen capture from Remote Play
│   ├── feature_extractor.py  # Computer vision processing
│   └── controller.py         # PlayStation controller interface
├── data/
│   ├── raw/                  # Raw CSV gameplay data
│   ├── preprocessed/         # Cleaned CSV files
│   └── processed/            # Training-ready NPZ files
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- PyTorch (ML framework)
- OpenCV (computer vision)
- mss (screen capture)
- vgamepad (controller emulation)
- pywin32 (Windows API)
- pandas, numpy (data processing)

### 2. Prepare Training Data

Place your gameplay CSV files in `data/raw/`, then:

```bash
# Clean the data
python models/preprocess.py

# Convert to NPZ format
python models/csv_to_npz.py
```

### 3. Train the Model

```bash
python models/train.py --epochs 50 --batch_size 32
```

### 4. Play Autonomously

1. Start PlayStation Remote Play
2. Launch EA FC and get to gameplay
3. Run the AI:

```bash
python models/play_game.py
```

Press `Ctrl+C` to stop.

## 📊 Feature Vector Schema

The system extracts a **20-feature vector** from each frame:

| Index | Feature | Description |
|-------|---------|-------------|
| 0-2 | Ball | Position (x, y) and velocity |
| 3-6 | Player | Position, stamina, speed |
| 7-10 | Opponent | Nearest opponent position and distance |
| 11-13 | Teammate | Nearest teammate position and distance |
| 14-19 | Context | Possession, attack mode, goal distance/angle, set-piece flag, time |

## 🎮 Action Space

The AI can perform **10 different actions**:

0. Pass
1. Shoot
2. Dribble
3. Tackle
4. Move Forward
5. Move Backward
6. Move Left
7. Move Right
8. Sprint
9. Skill Move

## 🔧 Configuration

### Training Parameters

Edit in `models/train.py` or use command-line arguments:

```bash
python models/train.py \
  --data_path data/processed/training_data.npz \
  --epochs 50 \
  --batch_size 32 \
  --learning_rate 0.001 \
  --model_save_path models/trained_model.pt
```

### Gameplay Parameters

Edit in `models/play_game.py` or use arguments:

```bash
python models/play_game.py \
  --model_path models/trained_model.pt \
  --device cuda  # or cpu
```

### Controller Heartbeat

The system sends a keep-alive signal every **8 seconds** to prevent idle detection. Adjust in `models/controller.py`:

```python
controller = PlayStationController(heartbeat_interval=8.0)
```

## 🐛 Troubleshooting

### "Remote Play window not found"
- Make sure PlayStation Remote Play is running and visible
- Check the window name matches (default: "PS Remote Play")

### "Model file not found"
- Train a model first using `train.py`
- Check the model path is correct

### "Frame capture failed"
- Ensure Remote Play window is not minimized
- Check if another program is blocking screen capture

### Controller inputs not working
- Install vgamepad: `pip install vgamepad`
- Run as administrator if needed
- Check Remote Play is focused

### Low FPS
- Close other applications
- Use GPU if available (`--device cuda`)
- Reduce capture resolution in `capture.py`

## 📈 Performance

- **Target FPS:** 30
- **Input Latency:** <50ms
- **Model Inference:** <10ms (GPU) / <30ms (CPU)
- **Heartbeat Interval:** 8 seconds

## 🔬 Technical Details

### Bug Fixes Applied

1. **Removed Softmax layer** - CrossEntropyLoss applies it internally
2. **Fixed label dtype** - Changed from float32 to long for classification
3. **Added CSV→NPZ conversion** - Bridges data pipeline gap

### Computer Vision

Uses color-based detection for:
- Ball (orange/yellow HSV range)
- Player indicator (blue HSV range)
- Jerseys (team color detection)

### Controller Emulation

Uses vgamepad to create a virtual Xbox 360 controller, which is compatible with PlayStation Remote Play.

## 📝 Data Format

### CSV Files (Raw Data)

Expected columns:
- Feature columns (ball position, player position, etc.)
- `action` - Action label (pass, shoot, etc.)
- `play_time` - Gameplay timestamp

### NPZ Files (Training Data)

```python
{
    'features': np.ndarray,  # Shape: (n_samples, 20)
    'labels': np.ndarray     # Shape: (n_samples,) - int64
}
```

## 🎯 Future Improvements

- [ ] Advanced computer vision (YOLO object detection)
- [ ] Reinforcement learning for self-play
- [ ] Tactical strategy selection
- [ ] Multi-model ensemble
- [ ] Real-time performance metrics
- [ ] Web-based monitoring dashboard

## ⚠️ Important Notes

1. **Controller Idle Issue:** The system implements a heartbeat mechanism to prevent the 8-10 second idle detection issue
2. **Training Data:** You need to provide your own gameplay data or generate synthetic data
3. **Model Performance:** Initial model may need tuning based on your specific gameplay style
4. **Legal:** This is for educational/research purposes only

## 📄 License

This project is for educational and research purposes.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Better computer vision models
- More sophisticated AI strategies
- Performance optimizations
- Additional game modes support

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Check gameplay.log for errors

---

**Status:** ✅ Functional - All components implemented and integrated

**Last Updated:** 2026-01-08
