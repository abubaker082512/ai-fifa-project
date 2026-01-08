"""
Feature Extraction from Game Frames
Converts raw frames into structured feature vectors using computer vision.
Uses OpenCV for image processing and color-based object detection.
"""

import cv2
import numpy as np
from typing import Dict, Tuple, Optional, List
import sys

try:
    from feature_schema import (
        FEATURE_VECTOR_SIZE, 
        FEATURE_INDICES,
        create_empty_feature_vector,
        validate_feature_vector
    )
except ImportError:
    print("ERROR: feature_schema.py not found")
    sys.exit(1)

class FIFAFeatureExtractor:
    """Extracts gameplay features from FIFA/EA FC frames."""
    
    def __init__(self, frame_width=1920, frame_height=1080):
        """
        Initialize feature extractor.
        
        Args:
            frame_width (int): Expected frame width
            frame_height (int): Expected frame height
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        # Color ranges for detection (HSV format)
        # These are initial estimates - may need tuning based on actual game
        self.ball_color_range = ((15, 100, 100), (35, 255, 255))  # Orange/yellow ball
        self.player_indicator_color = ((100, 150, 50), (140, 255, 255))  # Blue indicator
        self.teammate_color = ((100, 100, 100), (140, 255, 255))  # Blue jerseys
        self.opponent_color = ((0, 100, 100), (10, 255, 255))  # Red jerseys
        
        # Frame history for velocity calculation
        self.prev_ball_pos = None
        self.prev_player_pos = None
        self.prev_timestamp = None
        
        # Statistics
        self.frames_processed = 0
        
        print(f"Feature extractor initialized")
        print(f"  Target resolution: {frame_width}x{frame_height}")
        print(f"  Feature vector size: {FEATURE_VECTOR_SIZE}")
    
    def extract_features(self, frame: np.ndarray, timestamp: float = None) -> np.ndarray:
        """
        Extract feature vector from a game frame.
        
        Args:
            frame (np.ndarray): BGR frame from capture
            timestamp (float): Optional timestamp for velocity calculation
            
        Returns:
            np.ndarray: Feature vector of size FEATURE_VECTOR_SIZE
        """
        features = create_empty_feature_vector()
        
        if frame is None or frame.size == 0:
            return features
        
        try:
            # Resize frame if needed
            if frame.shape[:2] != (self.frame_height, self.frame_width):
                frame = cv2.resize(frame, (self.frame_width, self.frame_height))
            
            # Convert to HSV for color detection
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Extract ball position
            ball_x, ball_y = self._detect_ball(hsv)
            features[FEATURE_INDICES['ball_x']] = ball_x
            features[FEATURE_INDICES['ball_y']] = ball_y
            
            # Calculate ball velocity
            ball_velocity = self._calculate_velocity(
                (ball_x, ball_y), 
                self.prev_ball_pos, 
                timestamp, 
                self.prev_timestamp
            )
            features[FEATURE_INDICES['ball_velocity']] = ball_velocity
            self.prev_ball_pos = (ball_x, ball_y)
            
            # Extract controlled player position
            player_x, player_y = self._detect_controlled_player(hsv, frame)
            features[FEATURE_INDICES['player_x']] = player_x
            features[FEATURE_INDICES['player_y']] = player_y
            
            # Calculate player speed
            player_speed = self._calculate_velocity(
                (player_x, player_y),
                self.prev_player_pos,
                timestamp,
                self.prev_timestamp
            )
            features[FEATURE_INDICES['player_speed']] = player_speed
            self.prev_player_pos = (player_x, player_y)
            
            # Detect opponents and teammates
            opponent_x, opponent_y, opponent_dist = self._detect_nearest_opponent(
                hsv, player_x, player_y
            )
            features[FEATURE_INDICES['nearest_opponent_x']] = opponent_x
            features[FEATURE_INDICES['nearest_opponent_y']] = opponent_y
            features[FEATURE_INDICES['nearest_opponent_dist']] = opponent_dist
            
            teammate_x, teammate_y, teammate_dist = self._detect_nearest_teammate(
                hsv, player_x, player_y
            )
            features[FEATURE_INDICES['nearest_teammate_x']] = teammate_x
            features[FEATURE_INDICES['nearest_teammate_y']] = teammate_y
            features[FEATURE_INDICES['nearest_teammate_dist']] = teammate_dist
            
            # Game context features
            features[FEATURE_INDICES['possession']] = self._detect_possession(ball_x, ball_y, player_x, player_y)
            features[FEATURE_INDICES['attack_mode']] = 1.0 if ball_y > 0.5 else 0.0
            
            # Distance and angle to goal (opponent goal at top)
            goal_x, goal_y = 0.5, 0.0
            dx = goal_x - ball_x
            dy = goal_y - ball_y
            distance_to_goal = np.sqrt(dx**2 + dy**2)
            angle_to_goal = np.arctan2(dy, dx) / np.pi  # Normalize to [-1, 1]
            
            features[FEATURE_INDICES['distance_to_goal']] = distance_to_goal
            features[FEATURE_INDICES['angle_to_goal']] = angle_to_goal
            
            # Placeholder features (would need more sophisticated detection)
            features[FEATURE_INDICES['player_stamina']] = 0.8  # Placeholder
            features[FEATURE_INDICES['opponent_pressure']] = 0.0  # Placeholder
            features[FEATURE_INDICES['set_piece_flag']] = 0.0  # Placeholder
            features[FEATURE_INDICES['time_remaining']] = 0.5  # Placeholder
            
            # Update timestamp
            if timestamp is not None:
                self.prev_timestamp = timestamp
            
            # Validate before returning
            if not validate_feature_vector(features):
                print("WARNING: Invalid feature vector generated, using zeros")
                return create_empty_feature_vector()
            
            self.frames_processed += 1
            return features
            
        except Exception as e:
            print(f"Feature extraction error: {e}")
            return create_empty_feature_vector()
    
    def _detect_ball(self, hsv_frame: np.ndarray) -> Tuple[float, float]:
        """
        Detect ball position using color detection.
        
        Args:
            hsv_frame: Frame in HSV color space
            
        Returns:
            Tuple of (x, y) normalized positions (0-1)
        """
        try:
            # Create mask for ball color
            mask = cv2.inRange(hsv_frame, self.ball_color_range[0], self.ball_color_range[1])
            
            # Morphological operations to reduce noise
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Find largest contour (likely the ball)
                largest_contour = max(contours, key=cv2.contourArea)
                
                # Get centroid
                M = cv2.moments(largest_contour)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Normalize to 0-1
                    return cx / self.frame_width, cy / self.frame_height
        except:
            pass
        
        # Default: center of frame
        return 0.5, 0.5
    
    def _detect_controlled_player(self, hsv_frame: np.ndarray, bgr_frame: np.ndarray) -> Tuple[float, float]:
        """
        Detect controlled player position (usually has indicator above head).
        
        Args:
            hsv_frame: Frame in HSV color space
            bgr_frame: Original BGR frame
            
        Returns:
            Tuple of (x, y) normalized positions
        """
        try:
            # Look for player indicator (blue arrow/circle above player)
            mask = cv2.inRange(hsv_frame, self.player_indicator_color[0], self.player_indicator_color[1])
            
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                largest_contour = max(contours, key=cv2.contourArea)
                M = cv2.moments(largest_contour)
                
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    return cx / self.frame_width, cy / self.frame_height
        except:
            pass
        
        # Fallback: assume player near ball
        ball_x, ball_y = self._detect_ball(hsv_frame)
        return ball_x, ball_y
    
    def _detect_nearest_opponent(self, hsv_frame: np.ndarray, player_x: float, player_y: float) -> Tuple[float, float, float]:
        """
        Detect nearest opponent player.
        
        Args:
            hsv_frame: Frame in HSV color space
            player_x: Controlled player X position
            player_y: Controlled player Y position
            
        Returns:
            Tuple of (x, y, distance)
        """
        try:
            # Detect red jerseys (opponent team)
            mask = cv2.inRange(hsv_frame, self.opponent_color[0], self.opponent_color[1])
            
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Find nearest contour to player
                min_dist = float('inf')
                nearest_pos = (0.5, 0.5)
                
                for contour in contours:
                    M = cv2.moments(contour)
                    if M["m00"] > 0:
                        cx = M["m10"] / M["m00"] / self.frame_width
                        cy = M["m01"] / M["m00"] / self.frame_height
                        
                        dist = np.sqrt((cx - player_x)**2 + (cy - player_y)**2)
                        if dist < min_dist:
                            min_dist = dist
                            nearest_pos = (cx, cy)
                
                return nearest_pos[0], nearest_pos[1], min_dist
        except:
            pass
        
        # Placeholder: assume opponent at opposite side
        opponent_x = 1.0 - player_x
        opponent_y = 1.0 - player_y
        distance = np.sqrt((opponent_x - player_x)**2 + (opponent_y - player_y)**2)
        return opponent_x, opponent_y, distance
    
    def _detect_nearest_teammate(self, hsv_frame: np.ndarray, player_x: float, player_y: float) -> Tuple[float, float, float]:
        """
        Detect nearest teammate player.
        
        Args:
            hsv_frame: Frame in HSV color space
            player_x: Controlled player X position
            player_y: Controlled player Y position
            
        Returns:
            Tuple of (x, y, distance)
        """
        # Similar to opponent detection but for blue jerseys
        # Simplified placeholder implementation
        teammate_x = player_x + 0.2
        teammate_y = player_y + 0.1
        distance = 0.2
        return teammate_x, teammate_y, distance
    
    def _detect_possession(self, ball_x: float, ball_y: float, player_x: float, player_y: float) -> float:
        """
        Detect if we have possession based on ball proximity to player.
        
        Args:
            ball_x, ball_y: Ball position
            player_x, player_y: Player position
            
        Returns:
            1.0 if in possession, 0.0 otherwise
        """
        distance = np.sqrt((ball_x - player_x)**2 + (ball_y - player_y)**2)
        # If ball is very close to player, we have possession
        return 1.0 if distance < 0.05 else 0.0
    
    def _calculate_velocity(self, current_pos: Optional[Tuple[float, float]], 
                           prev_pos: Optional[Tuple[float, float]],
                           current_time: Optional[float],
                           prev_time: Optional[float]) -> float:
        """
        Calculate velocity based on position change.
        
        Args:
            current_pos: Current (x, y) position
            prev_pos: Previous (x, y) position
            current_time: Current timestamp
            prev_time: Previous timestamp
            
        Returns:
            Velocity magnitude (normalized)
        """
        if current_pos is None or prev_pos is None:
            return 0.0
        
        if current_time is None or prev_time is None:
            return 0.0
        
        dt = current_time - prev_time
        if dt <= 0:
            return 0.0
        
        dx = current_pos[0] - prev_pos[0]
        dy = current_pos[1] - prev_pos[1]
        
        velocity = np.sqrt(dx**2 + dy**2) / dt
        
        # Normalize (assuming max velocity of 1.0 per second)
        return min(velocity, 1.0)
    
    def get_stats(self) -> Dict[str, any]:
        """Get extraction statistics."""
        return {
            'frames_processed': self.frames_processed,
            'feature_vector_size': FEATURE_VECTOR_SIZE
        }

# Test and example usage
if __name__ == "__main__":
    print("=" * 60)
    print("Feature Extractor Test")
    print("=" * 60)
    
    # Create test frame (black with some colored regions)
    test_frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
    
    # Add a yellow circle (simulated ball)
    cv2.circle(test_frame, (960, 540), 20, (0, 255, 255), -1)
    
    # Add a blue circle (simulated player indicator)
    cv2.circle(test_frame, (800, 600), 30, (255, 0, 0), -1)
    
    # Initialize extractor
    extractor = FIFAFeatureExtractor()
    
    # Extract features
    print("\nExtracting features from test frame...")
    features = extractor.extract_features(test_frame, timestamp=0.0)
    
    print(f"\nExtracted features:")
    print(f"  Shape: {features.shape}")
    print(f"  Valid: {validate_feature_vector(features)}")
    print(f"\nFeature values:")
    print(f"  Ball position: ({features[0]:.3f}, {features[1]:.3f})")
    print(f"  Player position: ({features[3]:.3f}, {features[4]:.3f})")
    print(f"  Possession: {features[14]:.1f}")
    print(f"  Attack mode: {features[15]:.1f}")
    
    print(f"\nStatistics: {extractor.get_stats()}")
    print("\n✓ Feature extraction test complete")
