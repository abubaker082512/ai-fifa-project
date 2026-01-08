"""
PlayStation Remote Play Frame Capture
Captures frames from the Remote Play window using Python libraries.
Uses mss for fast screen capture and win32gui for window detection.
"""

import numpy as np
import cv2
import mss
import time
from typing import Optional, Tuple, Dict
import sys

try:
    import win32gui
    import win32con
except ImportError:
    print("ERROR: pywin32 not installed. Install with: pip install pywin32")
    sys.exit(1)

class RemotePlayCapture:
    """Captures frames from PlayStation Remote Play window."""
    
    def __init__(self, window_name="PS Remote Play", target_fps=30):
        """
        Initialize capture system.
        
        Args:
            window_name (str): Name of the Remote Play window (partial match)
            target_fps (int): Target frame capture rate
        """
        self.window_name = window_name
        self.target_fps = target_fps
        self.frame_delay = 1.0 / target_fps
        self.last_capture_time = 0
        self.window_handle = None
        self.capture_region = None
        self.sct = mss.mss()
        self.frame_count = 0
        
        print(f"Initializing Remote Play capture")
        print(f"  Target FPS: {target_fps}")
        print(f"  Window name: '{window_name}'")
        
        self._find_window()
    
    def _find_window(self):
        """Find the Remote Play window by name."""
        def callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if self.window_name.lower() in title.lower():
                    windows.append((hwnd, title))
        
        windows = []
        win32gui.EnumWindows(callback, windows)
        
        if not windows:
            raise RuntimeError(
                f"Remote Play window not found: '{self.window_name}'\n"
                f"Make sure PlayStation Remote Play is running and visible."
            )
        
        self.window_handle = windows[0][0]
        window_title = windows[0][1]
        print(f"✓ Found window: '{window_title}'")
        
        # Get window position and size
        try:
            rect = win32gui.GetWindowRect(self.window_handle)
            self.capture_region = {
                'left': rect[0],
                'top': rect[1],
                'width': rect[2] - rect[0],
                'height': rect[3] - rect[1]
            }
            print(f"  Window position: ({rect[0]}, {rect[1]})")
            print(f"  Capture size: {self.capture_region['width']}x{self.capture_region['height']}")
        except Exception as e:
            raise RuntimeError(f"Failed to get window dimensions: {e}")
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture a single frame from Remote Play.
        
        Returns:
            np.ndarray: BGR frame (OpenCV format) or None if capture fails
        """
        try:
            # Rate limiting to maintain target FPS
            current_time = time.time()
            elapsed = current_time - self.last_capture_time
            if elapsed < self.frame_delay:
                time.sleep(self.frame_delay - elapsed)
            
            # Capture screenshot
            screenshot = self.sct.grab(self.capture_region)
            
            # Convert to numpy array (BGRA -> BGR)
            frame = np.array(screenshot)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            
            self.last_capture_time = time.time()
            self.frame_count += 1
            
            return frame
            
        except Exception as e:
            print(f"Frame capture error: {e}")
            return None
    
    def get_frame_with_timestamp(self) -> Tuple[Optional[np.ndarray], float]:
        """
        Capture frame with timestamp.
        
        Returns:
            Tuple of (frame, timestamp)
        """
        timestamp = time.time()
        frame = self.capture_frame()
        return frame, timestamp
    
    def is_window_active(self) -> bool:
        """Check if Remote Play window is still active."""
        try:
            return win32gui.IsWindow(self.window_handle) and win32gui.IsWindowVisible(self.window_handle)
        except:
            return False
    
    def get_stats(self) -> Dict[str, any]:
        """
        Get capture statistics.
        
        Returns:
            Dictionary with capture stats
        """
        return {
            'frame_count': self.frame_count,
            'target_fps': self.target_fps,
            'window_active': self.is_window_active(),
            'capture_region': self.capture_region
        }
    
    def close(self):
        """Clean up resources."""
        try:
            self.sct.close()
            print(f"Capture system closed (captured {self.frame_count} frames)")
        except:
            pass

# Test and example usage
if __name__ == "__main__":
    print("=" * 60)
    print("Remote Play Capture Test")
    print("=" * 60)
    print("\nMake sure PlayStation Remote Play is running and visible!")
    print("Press Ctrl+C to stop\n")
    
    try:
        # Initialize capture
        capture = RemotePlayCapture(window_name="PS Remote Play", target_fps=30)
        
        print("\nCapturing frames (will capture 100 frames)...")
        print("Press Ctrl+C to stop early\n")
        
        start_time = time.time()
        successful_captures = 0
        failed_captures = 0
        
        for i in range(100):
            frame, timestamp = capture.get_frame_with_timestamp()
            
            if frame is not None:
                successful_captures += 1
                
                # Display every 10th frame
                if i % 10 == 0:
                    elapsed = time.time() - start_time
                    actual_fps = (i + 1) / elapsed if elapsed > 0 else 0
                    print(f"Frame {i+1:3d}: {frame.shape} | FPS: {actual_fps:.1f} | Timestamp: {timestamp:.3f}")
                    
                    # Show frame (optional - comment out if not needed)
                    cv2.imshow("Remote Play Capture Test", frame)
                    cv2.waitKey(1)
            else:
                failed_captures += 1
                print(f"Frame {i+1:3d}: Capture FAILED")
        
        # Final statistics
        total_time = time.time() - start_time
        avg_fps = successful_captures / total_time if total_time > 0 else 0
        
        print("\n" + "=" * 60)
        print("Capture Test Results")
        print("=" * 60)
        print(f"Total frames attempted: 100")
        print(f"Successful captures: {successful_captures}")
        print(f"Failed captures: {failed_captures}")
        print(f"Total time: {total_time:.2f}s")
        print(f"Average FPS: {avg_fps:.1f}")
        print(f"Window still active: {capture.is_window_active()}")
        print("=" * 60)
        
        # Cleanup
        capture.close()
        cv2.destroyAllWindows()
        
        print("\n✓ Capture test complete")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        try:
            capture.close()
            cv2.destroyAllWindows()
        except:
            pass
    except Exception as e:
        print(f"\n✗ Capture test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
