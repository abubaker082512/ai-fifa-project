# AI FIFA Dashboard - User Guide

## 🎮 What is the Dashboard?

A beautiful web-based interface to:
- ✅ Start/Stop the AI system with one click
- ✅ Monitor performance in real-time
- ✅ View live statistics (FPS, frames, uptime)
- ✅ See action distribution charts
- ✅ Track current AI decisions
- ✅ View system logs

---

## 🚀 Quick Start

### Step 1: Install Dashboard Dependencies

```bash
pip install flask flask-socketio python-socketio
```

Or reinstall all requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Start the Dashboard

```bash
python dashboard.py
```

**Expected output:**
```
============================================================
AI FIFA Dashboard
============================================================
Starting web server...
Dashboard will be available at: http://localhost:5000
Press Ctrl+C to stop
============================================================
```

### Step 3: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

You should see a beautiful purple gradient dashboard!

---

## 📋 Prerequisites (Before Starting AI)

Make sure these are ready:

- [ ] ✅ **Dashboard running** (`python dashboard.py`)
- [ ] ✅ **PlayStation Remote Play** running and visible
- [ ] ✅ **EA FC / FIFA** launched and in gameplay
- [ ] ✅ **Model trained** (`models/trained_model.pt` exists)
- [ ] ✅ **Dependencies installed**

---

## 🎯 Using the Dashboard

### Main Controls

1. **Model Path**: Path to your trained model
   - Default: `models/trained_model.pt`
   - Change if you have multiple models

2. **Device**: CPU or GPU
   - Select `CPU` for standard processing
   - Select `GPU (CUDA)` if you have NVIDIA GPU

3. **Start System**: Click to begin autonomous gameplay
   - System will initialize
   - Starts capturing frames
   - Begins sending controller inputs

4. **Stop System**: Click to stop gameplay
   - Gracefully shuts down
   - Saves final statistics

### Real-Time Statistics

The dashboard shows:

#### Current Action Display
- **Large text**: Current action being executed
- **Confidence bar**: How confident the AI is (0-100%)

#### Stats Cards
- **FPS**: Frames per second (target: 30)
- **Total Frames**: Number of frames processed
- **Uptime**: How long system has been running
- **Heartbeats**: Keep-alive signals sent

#### Charts
- **Action Distribution**: Bar chart showing which actions are used most
- **FPS Over Time**: Line chart tracking performance

#### System Log
- Real-time log messages
- Color-coded by type:
  - 🔵 Blue: Info
  - 🟢 Green: Success
  - 🟡 Orange: Warning
  - 🔴 Red: Error

---

## 🔧 Configuration

### Change Model Path

In the dashboard:
1. Update the "Model" field
2. Click "Start System"

Or edit `dashboard.py`:
```python
system_state['model_path'] = 'path/to/your/model.pt'
```

### Change Port

Edit `dashboard.py` (last line):
```python
socketio.run(app, host='0.0.0.0', port=5000, debug=False)
#                                        ^^^^ change this
```

### Enable Debug Mode

Edit `dashboard.py` (last line):
```python
socketio.run(app, host='0.0.0.0', port=5000, debug=True)
#                                                  ^^^^
```

---

## 📊 Understanding the Metrics

### FPS (Frames Per Second)
- **Target**: 30 FPS
- **Good**: 28-32 FPS
- **Acceptable**: 25-35 FPS
- **Poor**: <20 FPS or >40 FPS

**If FPS is low:**
- Close other applications
- Use GPU instead of CPU
- Check Remote Play connection

### Action Distribution
Shows which actions the AI uses most:
- **Balanced**: All actions used somewhat equally
- **Biased**: One action dominates (may need more training)

### Confidence
- **High (>80%)**: AI is very sure
- **Medium (50-80%)**: AI is somewhat sure
- **Low (<50%)**: AI is uncertain (may need better training)

---

## 🐛 Troubleshooting

### Dashboard won't start

**Error: "Address already in use"**
```bash
# Port 5000 is taken, change port in dashboard.py
# Or kill the process using port 5000
```

**Error: "flask not found"**
```bash
pip install flask flask-socketio
```

### Can't connect to dashboard

1. Check dashboard is running
2. Try: `http://127.0.0.1:5000` instead of `localhost`
3. Check firewall settings
4. Try different browser

### Start button doesn't work

**Check browser console (F12):**
- Look for JavaScript errors
- Check WebSocket connection

**Check dashboard terminal:**
- Look for error messages
- Verify model path is correct

### System starts but no gameplay

1. ✅ Remote Play must be running
2. ✅ Remote Play must be visible (not minimized)
3. ✅ EA FC must be in gameplay
4. ✅ Model file must exist

### Charts not updating

1. Refresh browser (F5)
2. Check WebSocket connection
3. Restart dashboard

---

## 🎨 Dashboard Features

### Visual Design
- **Glassmorphism**: Modern frosted glass effect
- **Gradient colors**: Purple/blue theme
- **Smooth animations**: Hover effects and transitions
- **Responsive**: Works on different screen sizes

### Real-Time Updates
- **WebSocket**: Live data streaming
- **No refresh needed**: Updates automatically
- **Low latency**: <100ms update delay

### Charts
- **Chart.js**: Professional charting library
- **Interactive**: Hover for details
- **Auto-scaling**: Adjusts to data range

---

## 📱 Access from Other Devices

### On Same Network

1. Find your computer's IP address:
   ```bash
   ipconfig  # Windows
   ```

2. Look for "IPv4 Address" (e.g., 192.168.1.100)

3. On other device, open browser:
   ```
   http://192.168.1.100:5000
   ```

### Security Note
Dashboard is not password-protected. Only use on trusted networks.

---

## 🔄 Workflow

### Typical Session

1. **Start Dashboard**
   ```bash
   python dashboard.py
   ```

2. **Open Browser**
   - Go to `http://localhost:5000`

3. **Prepare Game**
   - Start Remote Play
   - Launch EA FC
   - Get to gameplay

4. **Configure**
   - Set model path
   - Choose device (CPU/GPU)

5. **Start System**
   - Click "Start System"
   - Watch stats update

6. **Monitor**
   - Check FPS stays around 30
   - Watch action distribution
   - Review logs for errors

7. **Stop When Done**
   - Click "Stop System"
   - Review final statistics

8. **Close Dashboard**
   - Press Ctrl+C in terminal

---

## 📊 Performance Tips

### For Best Results:

1. **Use GPU** if available
   - Much faster inference
   - Better FPS stability

2. **Close Other Apps**
   - Free up CPU/memory
   - Reduce interference

3. **Stable Internet**
   - Remote Play needs good connection
   - Affects frame quality

4. **Focus Remote Play**
   - Keep window visible
   - Don't minimize

---

## 🎯 Advanced Usage

### Multiple Models

Test different models:
1. Train multiple models
2. Change model path in dashboard
3. Compare performance

### Recording Sessions

Dashboard logs are saved to console. To save:
```bash
python dashboard.py > dashboard_log.txt 2>&1
```

### API Access

Dashboard provides REST API:

```bash
# Get status
curl http://localhost:5000/api/status

# Start system
curl -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"model_path": "models/trained_model.pt", "device": "cpu"}'

# Stop system
curl -X POST http://localhost:5000/api/stop
```

---

## 🆘 Getting Help

If issues persist:

1. **Check logs**: Terminal output from dashboard
2. **Check browser console**: F12 → Console tab
3. **Verify prerequisites**: Use checklist above
4. **Test components**: Run individual tests first

---

## ✅ Quick Checklist

Before clicking "Start System":

```
□ Dashboard running (python dashboard.py)
□ Browser open (http://localhost:5000)
□ Remote Play running and visible
□ EA FC in gameplay
□ Model file exists
□ Model path correct in dashboard
□ Device selected (CPU/GPU)
```

---

**Dashboard Version**: 1.0  
**Last Updated**: 2026-01-08  
**Port**: 5000 (default)
