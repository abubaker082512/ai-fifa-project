"""
PlayStation Controller Interface
Sends controller inputs to Remote Play using Python libraries.
Uses vgamepad for virtual Xbox controller emulation (compatible with Remote Play).
"""

import time
import sys
from typing import Dict, Optional

try:
    import vgamepad as vg
except ImportError:
    print("ERROR: vgamepad not installed. Install with: pip install vgamepad")
    sys.exit(1)

try:
    from feature_schema import ACTION_SPACE, get_action_name
except ImportError:
    print("ERROR: feature_schema.py not found")
    sys.exit(1)

class PlayStationController:
    """Manages PlayStation controller input via Remote Play."""
    
    def __init__(self, heartbeat_interval=8.0):
        """
        Initialize controller interface.
        
        Args:
            heartbeat_interval (float): Seconds between keep-alive inputs
        """
        self.heartbeat_interval = heartbeat_interval
        self.last_input_time = time.time()
        self.last_heartbeat_time = time.time()
        
        # Initialize virtual gamepad
        try:
            self.gamepad = vg.VX360Gamepad()
            print("✓ Virtual gamepad initialized")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize gamepad: {e}")
        
        # Button mapping (Xbox controller buttons for Remote Play)
        self.button_map = {
            'X': vg.XUSB_BUTTON.XUSB_GAMEPAD_A,          # PlayStation X = Xbox A
            'O': vg.XUSB_BUTTON.XUSB_GAMEPAD_B,          # PlayStation O = Xbox B
            'Square': vg.XUSB_BUTTON.XUSB_GAMEPAD_X,     # PlayStation Square = Xbox X
            'Triangle': vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,   # PlayStation Triangle = Xbox Y
            'L1': vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
            'R1': vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
            'L2': 'LEFT_TRIGGER',
            'R2': 'RIGHT_TRIGGER',
            'L3': vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
            'R3': vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
        }
        
        # Statistics
        self.actions_executed = 0
        self.heartbeats_sent = 0
        
        print(f"Controller interface initialized")
        print(f"  Heartbeat interval: {heartbeat_interval}s")
    
    def execute_action(self, action_id: int):
        """
        Execute a game action.
        
        Args:
            action_id (int): Action ID from ACTION_SPACE
        """
        action_name = get_action_name(action_id)
        
        try:
            # Execute action based on type
            if action_name == 'pass':
                self._press_button('X', duration=0.1)
            
            elif action_name == 'shoot':
                self._press_button('O', duration=0.2)
            
            elif action_name == 'dribble':
                # Move stick forward while holding sprint
                self._move_stick(0.5, 1.0, duration=0.3)
            
            elif action_name == 'tackle':
                self._press_button('Square', duration=0.1)
            
            elif action_name == 'move_forward':
                self._move_stick(0.5, 1.0, duration=0.2)
            
            elif action_name == 'move_backward':
                self._move_stick(0.5, 0.0, duration=0.2)
            
            elif action_name == 'move_left':
                self._move_stick(0.0, 0.5, duration=0.2)
            
            elif action_name == 'move_right':
                self._move_stick(1.0, 0.5, duration=0.2)
            
            elif action_name == 'sprint':
                self._press_button('R1', duration=0.3)
                self._move_stick(0.5, 1.0, duration=0.3)
            
            elif action_name == 'skill_move':
                # Right stick movement for skill
                self._move_right_stick(0.7, 0.7, duration=0.2)
            
            else:
                print(f"WARNING: Unknown action: {action_name}")
                return
            
            self.last_input_time = time.time()
            self.actions_executed += 1
            
        except Exception as e:
            print(f"Action execution error: {e}")
    
    def _press_button(self, button_name: str, duration: float = 0.1):
        """
        Press a button for specified duration.
        
        Args:
            button_name: Name of button to press
            duration: How long to hold button (seconds)
        """
        if button_name not in self.button_map:
            print(f"WARNING: Unknown button: {button_name}")
            return
        
        button = self.button_map[button_name]
        
        # Handle triggers separately
        if button_name in ['L2', 'R2']:
            if button_name == 'L2':
                self.gamepad.left_trigger_float(value_float=1.0)
            else:
                self.gamepad.right_trigger_float(value_float=1.0)
            self.gamepad.update()
            time.sleep(duration)
            
            if button_name == 'L2':
                self.gamepad.left_trigger_float(value_float=0.0)
            else:
                self.gamepad.right_trigger_float(value_float=0.0)
            self.gamepad.update()
        else:
            # Regular button
            self.gamepad.press_button(button=button)
            self.gamepad.update()
            time.sleep(duration)
            self.gamepad.release_button(button=button)
            self.gamepad.update()
    
    def _move_stick(self, x: float, y: float, duration: float = 0.2):
        """
        Move left analog stick.
        
        Args:
            x (float): X position (0.0 = left, 0.5 = center, 1.0 = right)
            y (float): Y position (0.0 = down, 0.5 = center, 1.0 = up)
            duration (float): How long to hold position
        """
        # Convert 0-1 range to -32768 to 32767
        stick_x = int((x - 0.5) * 65535)
        stick_y = int((0.5 - y) * 65535)  # Invert Y axis
        
        # Clamp values
        stick_x = max(-32768, min(32767, stick_x))
        stick_y = max(-32768, min(32767, stick_y))
        
        self.gamepad.left_joystick(x_value=stick_x, y_value=stick_y)
        self.gamepad.update()
        time.sleep(duration)
        
        # Return to center
        self.gamepad.left_joystick(x_value=0, y_value=0)
        self.gamepad.update()
    
    def _move_right_stick(self, x: float, y: float, duration: float = 0.2):
        """
        Move right analog stick (for skill moves).
        
        Args:
            x (float): X position (0.0 to 1.0)
            y (float): Y position (0.0 to 1.0)
            duration (float): How long to hold position
        """
        # Convert 0-1 range to -32768 to 32767
        stick_x = int((x - 0.5) * 65535)
        stick_y = int((0.5 - y) * 65535)  # Invert Y axis
        
        # Clamp values
        stick_x = max(-32768, min(32767, stick_x))
        stick_y = max(-32768, min(32767, stick_y))
        
        self.gamepad.right_joystick(x_value=stick_x, y_value=stick_y)
        self.gamepad.update()
        time.sleep(duration)
        
        # Return to center
        self.gamepad.right_joystick(x_value=0, y_value=0)
        self.gamepad.update()
    
    def send_heartbeat(self):
        """
        Send keep-alive input to prevent idle detection.
        This is CRITICAL to prevent the 8-10 second idle issue.
        """
        current_time = time.time()
        
        # Check if heartbeat is needed
        if current_time - self.last_input_time >= self.heartbeat_interval:
            # Send minimal input (L3 button press - least disruptive)
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB)
            self.gamepad.update()
            time.sleep(0.01)
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB)
            self.gamepad.update()
            
            self.last_input_time = current_time
            self.last_heartbeat_time = current_time
            self.heartbeats_sent += 1
            
            # Only log occasionally to avoid spam
            if self.heartbeats_sent % 10 == 0:
                print(f"[Heartbeat] Sent #{self.heartbeats_sent} at {current_time:.2f}")
    
    def reset(self):
        """Reset all controller inputs to neutral."""
        try:
            self.gamepad.reset()
            self.gamepad.update()
            print("Controller reset to neutral state")
        except Exception as e:
            print(f"Controller reset error: {e}")
    
    def get_stats(self) -> Dict[str, any]:
        """
        Get controller statistics.
        
        Returns:
            Dictionary with controller stats
        """
        return {
            'actions_executed': self.actions_executed,
            'heartbeats_sent': self.heartbeats_sent,
            'last_input_time': self.last_input_time,
            'last_heartbeat_time': self.last_heartbeat_time,
            'time_since_last_input': time.time() - self.last_input_time
        }

# Test and example usage
if __name__ == "__main__":
    print("=" * 60)
    print("Controller Interface Test")
    print("=" * 60)
    print("\nThis will test controller inputs.")
    print("Make sure Remote Play is running and focused!")
    print("Press Ctrl+C to stop\n")
    
    try:
        # Initialize controller
        controller = PlayStationController(heartbeat_interval=8.0)
        
        print("\nTesting all actions...")
        print("(You should see inputs in Remote Play)\n")
        
        # Test each action
        for action_id in range(len(ACTION_SPACE)):
            action_name = get_action_name(action_id)
            print(f"Testing action {action_id}: {action_name}")
            controller.execute_action(action_id)
            time.sleep(0.5)
        
        print("\nTesting heartbeat mechanism...")
        print("Waiting 9 seconds to trigger heartbeat...\n")
        
        start_time = time.time()
        while time.time() - start_time < 10:
            controller.send_heartbeat()
            time.sleep(0.1)
        
        # Print statistics
        stats = controller.get_stats()
        print("\n" + "=" * 60)
        print("Test Statistics")
        print("=" * 60)
        print(f"Actions executed: {stats['actions_executed']}")
        print(f"Heartbeats sent: {stats['heartbeats_sent']}")
        print(f"Time since last input: {stats['time_since_last_input']:.2f}s")
        print("=" * 60)
        
        # Reset controller
        controller.reset()
        
        print("\n✓ Controller test complete")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        try:
            controller.reset()
        except:
            pass
    except Exception as e:
        print(f"\n✗ Controller test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
