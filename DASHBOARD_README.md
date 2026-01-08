# 🎮 AI FIFA Dashboard - Quick Reference

## Start Dashboard

```bash
# 1. Install dashboard dependencies (one-time)
pip install flask flask-socketio python-socketio

# 2. Start the dashboard server
python dashboard.py

# 3. Open browser
# Go to: http://localhost:5000
```

## Features

### ✅ What You Can Do

- **Start/Stop AI System** - One-click control
- **Monitor FPS** - Real-time performance tracking
- **View Actions** - See what AI is doing
- **Action Charts** - Visual distribution of decisions
- **System Logs** - Live error/status messages
- **Confidence Meter** - How sure the AI is

### 📊 Dashboard Sections

1. **Control Panel** (Top)
   - Start/Stop buttons
   - Model path selector
   - CPU/GPU toggle
   - Status indicator

2. **Current Action** (Big display)
   - Shows current AI decision
   - Confidence bar (0-100%)

3. **Stats Cards**
   - FPS (frames per second)
   - Total frames processed
   - Uptime (seconds)
   - Heartbeats sent

4. **Charts**
   - Action distribution (bar chart)
   - FPS over time (line chart)

5. **System Log**
   - Real-time messages
   - Color-coded by type

## Before Starting

### Prerequisites Checklist

```
□ Dashboard running (python dashboard.py)
□ Browser open (http://localhost:5000)
□ PlayStation Remote Play running
□ EA FC launched and in gameplay
□ Model trained (models/trained_model.pt exists)
```

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Dashboard won't start | `pip install flask flask-socketio` |
| Can't access dashboard | Try `http://127.0.0.1:5000` |
| Start button disabled | Check model file exists |
| No gameplay happening | Verify Remote Play is visible |
| Charts not updating | Refresh browser (F5) |

## Screenshots

### Main Dashboard
- Purple gradient background
- Glassmorphism cards
- Real-time updating stats
- Interactive charts

### When Running
- Green status indicator
- Live FPS counter
- Action updates every frame
- Confidence bar animating

## Advanced

### API Endpoints

```bash
# Get status
GET http://localhost:5000/api/status

# Start system
POST http://localhost:5000/api/start
Body: {"model_path": "models/trained_model.pt", "device": "cpu"}

# Stop system
POST http://localhost:5000/api/stop
```

### Change Port

Edit `dashboard.py` line 285:
```python
socketio.run(app, host='0.0.0.0', port=5000)  # Change 5000
```

## Files Created

- `dashboard.py` - Flask backend server
- `templates/dashboard.html` - Web interface
- `DASHBOARD_GUIDE.md` - Full documentation

## Next Steps

1. Start dashboard: `python dashboard.py`
2. Open browser: `http://localhost:5000`
3. Click "Start System"
4. Watch your AI play!

---

**Port**: 5000  
**Framework**: Flask + Socket.IO  
**Charts**: Chart.js  
**Updates**: Real-time via WebSocket
