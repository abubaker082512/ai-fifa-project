"""
AI FIFA Autonomous Gameplay System
Modified version that integrates all components for real PlayStation gameplay.
"""

import torch
import numpy as np
import argparse
import time
import sys
import os
import logging

# Add models directory to path
sys.path.append(os.path.dirname(__file__))

# Import new components
try:
    from capture import RemotePlayCapture
    from feature_extractor import FIFAFeatureExtractor
    from controller import PlayStationController
    from feature_schema import FEATURE_VECTOR_SIZE, NUM_ACTIONS, get_action_name
except ImportError as e:
    print(f"ERROR: Failed to import required modules: {e}")
    print("Make sure all component files are in the models/ directory")
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('gameplay.log'),
        logging.StreamHandler()
    ]
)

class NeuralNetwork(torch.nn.Module):
    """
    Neural network architecture for the FIFA AI model.
    MODIFIED: Removed Softmax layer (CrossEntropyLoss handles it)
    """
    def __init__(self, input_size, hidden_size, output_size):
        super(NeuralNetwork, self).__init__()
        self.model = torch.nn.Sequential(
            torch.nn.Linear(input_size, hidden_size),
            torch.nn.ReLU(),
            torch.nn.Linear(hidden_size, output_size)
            # Softmax removed - applied during inference
        )
    
    def forward(self, x):
        return self.model(x)

def load_model(model_path, input_size, hidden_size, output_size):
    """
    Load the trained model.
    
    Args:
        model_path (str): Path to the trained model
        input_size (int): Number of input features
        hidden_size (int): Size of hidden layers
        output_size (int): Number of output actions
    
    Returns:
        model: Trained PyTorch model
    """
    model = NeuralNetwork(input_size, hidden_size, output_size)
    try:
        model.load_state_dict(torch.load(model_path))
        logging.info(f"✓ Model loaded from {model_path}")
    except FileNotFoundError:
        logging.error(f"Model file not found: {model_path}")
        logging.error("Please train a model first using train.py")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Error loading model: {e}")
        sys.exit(1)
    
    model.eval()
    return model

def play_game(model, device='cpu'):
    """
    Main gameplay loop - COMPLETELY REWRITTEN.
    
    This replaces the placeholder logic with:
    1. Real frame capture from Remote Play
    2. Feature extraction from frames
    3. AI decision making
    4. Controller input sending
    5. Continuous heartbeat to prevent idle
    
    Args:
        model: Trained PyTorch model
        device: Device to run model on ('cpu' or 'cuda')
    """
    logging.info("=" * 60)
    logging.info("AI FIFA Autonomous Gameplay System")
    logging.info("=" * 60)
    logging.info("Initializing components...")
    
    # Initialize all components
    try:
        capture = RemotePlayCapture(window_name="PS Remote Play", target_fps=30)
        extractor = FIFAFeatureExtractor()
        controller = PlayStationController(heartbeat_interval=8.0)
    except Exception as e:
        logging.error(f"Initialization failed: {e}")
        logging.error("Make sure PlayStation Remote Play is running!")
        sys.exit(1)
    
    logging.info("✓ All systems initialized")
    logging.info(f"✓ Model device: {device}")
    logging.info("=" * 60)
    logging.info("Starting gameplay loop...")
    logging.info("Press Ctrl+C to stop")
    logging.info("=" * 60)
    
    # Gameplay statistics
    frame_count = 0
    start_time = time.time()
    action_counts = {i: 0 for i in range(NUM_ACTIONS)}
    
    try:
        while True:
            loop_start = time.time()
            
            # 1. CAPTURE FRAME
            frame, timestamp = capture.get_frame_with_timestamp()
            
            if frame is None:
                logging.warning("Frame capture failed, retrying...")
                time.sleep(0.1)
                continue
            
            # 2. EXTRACT FEATURES
            features = extractor.extract_features(frame, timestamp)
            
            # 3. AI DECISION
            state_tensor = torch.tensor(features, dtype=torch.float32).unsqueeze(0).to(device)
            
            with torch.no_grad():
                action_logits = model(state_tensor)
                action_probs = torch.softmax(action_logits, dim=1)
                action = torch.argmax(action_probs).item()
                confidence = action_probs[0, action].item()
            
            # 4. EXECUTE ACTION
            controller.execute_action(action)
            action_counts[action] += 1
            
            # 5. HEARTBEAT (CRITICAL - prevents idle detection)
            controller.send_heartbeat()
            
            # 6. LOGGING (every 30 frames = ~1 second)
            frame_count += 1
            if frame_count % 30 == 0:
                elapsed = time.time() - start_time
                fps = frame_count / elapsed
                action_name = get_action_name(action)
                
                logging.info(
                    f"Frame {frame_count:5d} | "
                    f"FPS: {fps:4.1f} | "
                    f"Action: {action} ({action_name:12s}) | "
                    f"Conf: {confidence:.2f}"
                )
            
            # Frame timing to maintain target FPS
            loop_time = time.time() - loop_start
            if loop_time < 0.033:  # Target 30 FPS
                time.sleep(0.033 - loop_time)
    
    except KeyboardInterrupt:
        logging.info("\n" + "=" * 60)
        logging.info("Stopping gameplay...")
        logging.info("=" * 60)
    
    except Exception as e:
        logging.error(f"Gameplay error: {e}", exc_info=True)
    
    finally:
        # Cleanup and statistics
        try:
            controller.reset()
            capture.close()
        except:
            pass
        
        # Final statistics
        total_time = time.time() - start_time
        avg_fps = frame_count / total_time if total_time > 0 else 0
        
        logging.info("\n" + "=" * 60)
        logging.info("Gameplay Session Summary")
        logging.info("=" * 60)
        logging.info(f"Total frames: {frame_count}")
        logging.info(f"Total time: {total_time:.1f}s")
        logging.info(f"Average FPS: {avg_fps:.1f}")
        
        # Action distribution
        logging.info("\nAction Distribution:")
        for action_id in range(NUM_ACTIONS):
            count = action_counts[action_id]
            percentage = (count / frame_count * 100) if frame_count > 0 else 0
            action_name = get_action_name(action_id)
            logging.info(f"  {action_id} ({action_name:12s}): {count:5d} ({percentage:5.1f}%)")
        
        # Controller stats
        controller_stats = controller.get_stats()
        logging.info(f"\nController Statistics:")
        logging.info(f"  Actions executed: {controller_stats['actions_executed']}")
        logging.info(f"  Heartbeats sent: {controller_stats['heartbeats_sent']}")
        
        logging.info("=" * 60)
        logging.info("✓ Gameplay session ended")
        logging.info("=" * 60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Play FIFA using AI model with autonomous control",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python play_game.py
  python play_game.py --model_path models/trained_model.pt
  python play_game.py --device cuda

Requirements:
  - PlayStation Remote Play must be running and visible
  - Trained model file must exist
  - All component files must be in models/ directory
        """
    )
    
    parser.add_argument("--model_path", type=str, default="models/trained_model.pt",
                        help="Path to trained model")
    parser.add_argument("--device", type=str, 
                        default="cuda" if torch.cuda.is_available() else "cpu",
                        help="Device to run model on (cpu or cuda)")
    
    args = parser.parse_args()
    
    # Use schema-defined sizes
    input_size = FEATURE_VECTOR_SIZE
    hidden_size = 128
    output_size = NUM_ACTIONS
    
    logging.info("AI FIFA Autonomous Gameplay System")
    logging.info(f"Model path: {args.model_path}")
    logging.info(f"Model configuration: input={input_size}, hidden={hidden_size}, output={output_size}")
    logging.info(f"Device: {args.device}")
    logging.info("")
    
    try:
        # Load model
        ai_model = load_model(args.model_path, input_size, hidden_size, output_size)
        ai_model.to(args.device)
        
        # Start gameplay
        play_game(ai_model, device=args.device)
        
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

