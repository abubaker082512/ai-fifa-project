"""
AI FIFA Dashboard - Web Interface
Flask-based dashboard for controlling and monitoring the AI FIFA system.
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import time
import json
import os
import sys
from datetime import datetime

# Add models directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))

try:
    from models.feature_schema import ACTION_SPACE, NUM_ACTIONS, get_action_name
except ImportError:
    print("Warning: Could not import feature_schema")
    ACTION_SPACE = {}
    NUM_ACTIONS = 10

app = Flask(__name__)
app.config['SECRET_KEY'] = 'fifa-ai-dashboard-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
system_state = {
    'running': False,
    'model_loaded': False,
    'model_path': 'models/trained_model.pt',
    'device': 'cpu',
    'fps': 0,
    'total_frames': 0,
    'uptime': 0,
    'current_action': None,
    'action_confidence': 0,
    'action_counts': {i: 0 for i in range(NUM_ACTIONS)},
    'heartbeats_sent': 0,
    'errors': [],
    'start_time': None,
    'last_update': None
}

gameplay_thread = None
gameplay_running = False

def run_gameplay_system():
    """Run the AI gameplay system in a separate thread."""
    global system_state, gameplay_running
    
    try:
        import torch
        import numpy as np
        from models.capture import RemotePlayCapture
        from models.feature_extractor import FIFAFeatureExtractor
        from models.controller import PlayStationController
        from models.play_game import NeuralNetwork, load_model
        
        # Initialize components
        socketio.emit('status', {'message': 'Initializing components...', 'type': 'info'})
        
        capture = RemotePlayCapture(window_name="PS Remote Play", target_fps=30)
        extractor = FIFAFeatureExtractor()
        controller = PlayStationController(heartbeat_interval=8.0)
        
        # Load model
        socketio.emit('status', {'message': 'Loading model...', 'type': 'info'})
        input_size = 20
        hidden_size = 128
        output_size = NUM_ACTIONS
        
        model = load_model(system_state['model_path'], input_size, hidden_size, output_size)
        device = system_state['device']
        model.to(device)
        
        system_state['model_loaded'] = True
        system_state['start_time'] = time.time()
        
        socketio.emit('status', {'message': 'System started successfully!', 'type': 'success'})
        
        # Main gameplay loop
        frame_count = 0
        start_time = time.time()
        
        while gameplay_running:
            loop_start = time.time()
            
            # Capture frame
            frame, timestamp = capture.get_frame_with_timestamp()
            
            if frame is None:
                socketio.emit('status', {'message': 'Frame capture failed', 'type': 'warning'})
                time.sleep(0.1)
                continue
            
            # Extract features
            features = extractor.extract_features(frame, timestamp)
            
            # AI decision
            state_tensor = torch.tensor(features, dtype=torch.float32).unsqueeze(0).to(device)
            
            with torch.no_grad():
                action_logits = model(state_tensor)
                action_probs = torch.softmax(action_logits, dim=1)
                action = torch.argmax(action_probs).item()
                confidence = action_probs[0, action].item()
            
            # Execute action
            controller.execute_action(action)
            
            # Send heartbeat
            controller.send_heartbeat()
            
            # Update statistics
            frame_count += 1
            system_state['total_frames'] = frame_count
            system_state['current_action'] = action
            system_state['action_confidence'] = confidence
            system_state['action_counts'][action] += 1
            system_state['heartbeats_sent'] = controller.heartbeats_sent
            
            elapsed = time.time() - start_time
            system_state['fps'] = frame_count / elapsed if elapsed > 0 else 0
            system_state['uptime'] = elapsed
            system_state['last_update'] = time.time()
            
            # Emit update every 10 frames
            if frame_count % 10 == 0:
                socketio.emit('update', {
                    'fps': round(system_state['fps'], 1),
                    'total_frames': frame_count,
                    'uptime': round(elapsed, 1),
                    'current_action': get_action_name(action),
                    'action_id': action,
                    'confidence': round(confidence, 2),
                    'action_counts': system_state['action_counts'],
                    'heartbeats': system_state['heartbeats_sent']
                })
            
            # Frame timing
            loop_time = time.time() - loop_start
            if loop_time < 0.033:
                time.sleep(0.033 - loop_time)
        
        # Cleanup
        controller.reset()
        capture.close()
        socketio.emit('status', {'message': 'System stopped', 'type': 'info'})
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        system_state['errors'].append({'time': datetime.now().isoformat(), 'message': error_msg})
        socketio.emit('status', {'message': error_msg, 'type': 'error'})
        system_state['running'] = False
        gameplay_running = False

@app.route('/')
def index():
    """Render the main dashboard page."""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get current system status."""
    return jsonify(system_state)

@app.route('/api/start', methods=['POST'])
def start_system():
    """Start the AI gameplay system."""
    global gameplay_thread, gameplay_running, system_state
    
    if system_state['running']:
        return jsonify({'success': False, 'message': 'System already running'})
    
    # Get configuration from request
    data = request.json or {}
    system_state['model_path'] = data.get('model_path', 'models/trained_model.pt')
    system_state['device'] = data.get('device', 'cpu')
    
    # Check if model exists
    if not os.path.exists(system_state['model_path']):
        return jsonify({'success': False, 'message': f'Model not found: {system_state["model_path"]}'})
    
    # Start gameplay thread
    gameplay_running = True
    system_state['running'] = True
    system_state['total_frames'] = 0
    system_state['action_counts'] = {i: 0 for i in range(NUM_ACTIONS)}
    system_state['heartbeats_sent'] = 0
    system_state['errors'] = []
    
    gameplay_thread = threading.Thread(target=run_gameplay_system)
    gameplay_thread.daemon = True
    gameplay_thread.start()
    
    return jsonify({'success': True, 'message': 'System starting...'})

@app.route('/api/stop', methods=['POST'])
def stop_system():
    """Stop the AI gameplay system."""
    global gameplay_running, system_state
    
    if not system_state['running']:
        return jsonify({'success': False, 'message': 'System not running'})
    
    gameplay_running = False
    system_state['running'] = False
    
    return jsonify({'success': True, 'message': 'System stopping...'})

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    """Get or update configuration."""
    if request.method == 'POST':
        data = request.json
        system_state['model_path'] = data.get('model_path', system_state['model_path'])
        system_state['device'] = data.get('device', system_state['device'])
        return jsonify({'success': True, 'config': {
            'model_path': system_state['model_path'],
            'device': system_state['device']
        }})
    else:
        return jsonify({
            'model_path': system_state['model_path'],
            'device': system_state['device']
        })

@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    emit('status', {'message': 'Connected to dashboard', 'type': 'info'})
    emit('update', {
        'fps': system_state['fps'],
        'total_frames': system_state['total_frames'],
        'uptime': system_state['uptime'],
        'current_action': get_action_name(system_state['current_action']) if system_state['current_action'] is not None else 'None',
        'action_id': system_state['current_action'],
        'confidence': system_state['action_confidence'],
        'action_counts': system_state['action_counts'],
        'heartbeats': system_state['heartbeats_sent']
    })

if __name__ == '__main__':
    print("=" * 60)
    print("AI FIFA Dashboard")
    print("=" * 60)
    print("Starting web server...")
    print("Dashboard will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
