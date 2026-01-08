"""
Feature Schema Definition for AI FIFA System
This file defines the standardized feature vector used throughout the system.
All components must use this schema for consistency.
"""

import numpy as np
from typing import Dict, List, Tuple

# Feature vector size (must match model input_size)
FEATURE_VECTOR_SIZE = 20

# Feature indices (for documentation and extraction)
FEATURE_INDICES = {
    # Ball features (0-2)
    'ball_x': 0,           # Ball X position (normalized 0-1)
    'ball_y': 1,           # Ball Y position (normalized 0-1)
    'ball_velocity': 2,    # Ball movement speed (normalized)
    
    # Controlled player features (3-6)
    'player_x': 3,         # Controlled player X position
    'player_y': 4,         # Controlled player Y position
    'player_stamina': 5,   # Player stamina (0-1)
    'player_speed': 6,     # Player current speed
    
    # Opponent features (7-10)
    'nearest_opponent_x': 7,      # Closest opponent X
    'nearest_opponent_y': 8,      # Closest opponent Y
    'nearest_opponent_dist': 9,   # Distance to nearest opponent
    'opponent_pressure': 10,      # Number of nearby opponents
    
    # Teammate features (11-13)
    'nearest_teammate_x': 11,     # Closest teammate X
    'nearest_teammate_y': 12,     # Closest teammate Y
    'nearest_teammate_dist': 13,  # Distance to nearest teammate
    
    # Game context (14-19)
    'possession': 14,      # 1 if we have ball, 0 otherwise
    'attack_mode': 15,     # 1 if attacking, 0 if defending
    'distance_to_goal': 16,  # Distance to opponent goal
    'angle_to_goal': 17,   # Angle to opponent goal
    'set_piece_flag': 18,  # 1 if set piece situation
    'time_remaining': 19,  # Match time remaining (normalized)
}

# Action space definition
ACTION_SPACE = {
    0: 'pass',
    1: 'shoot',
    2: 'dribble',
    3: 'tackle',
    4: 'move_forward',
    5: 'move_backward',
    6: 'move_left',
    7: 'move_right',
    8: 'sprint',
    9: 'skill_move'
}

NUM_ACTIONS = len(ACTION_SPACE)

def create_empty_feature_vector() -> np.ndarray:
    """Create a zero-initialized feature vector."""
    return np.zeros(FEATURE_VECTOR_SIZE, dtype=np.float32)

def validate_feature_vector(features: np.ndarray) -> bool:
    """
    Validate feature vector shape and values.
    
    Args:
        features: Feature vector to validate
        
    Returns:
        True if valid, False otherwise
    """
    if features.shape != (FEATURE_VECTOR_SIZE,):
        return False
    if not np.all(np.isfinite(features)):
        return False
    return True

def get_action_name(action_id: int) -> str:
    """
    Convert action ID to human-readable name.
    
    Args:
        action_id: Action ID (0-9)
        
    Returns:
        Action name string
    """
    return ACTION_SPACE.get(action_id, 'unknown')

def get_feature_description() -> str:
    """
    Get a formatted description of the feature schema.
    
    Returns:
        Multi-line string describing all features
    """
    desc = f"Feature Vector Schema (Size: {FEATURE_VECTOR_SIZE})\n"
    desc += "=" * 50 + "\n\n"
    
    desc += "Ball Features (indices 0-2):\n"
    desc += "  0: ball_x - Ball X position (0-1)\n"
    desc += "  1: ball_y - Ball Y position (0-1)\n"
    desc += "  2: ball_velocity - Ball speed\n\n"
    
    desc += "Player Features (indices 3-6):\n"
    desc += "  3: player_x - Controlled player X\n"
    desc += "  4: player_y - Controlled player Y\n"
    desc += "  5: player_stamina - Stamina level\n"
    desc += "  6: player_speed - Current speed\n\n"
    
    desc += "Opponent Features (indices 7-10):\n"
    desc += "  7-8: nearest_opponent position\n"
    desc += "  9: nearest_opponent_dist\n"
    desc += "  10: opponent_pressure\n\n"
    
    desc += "Teammate Features (indices 11-13):\n"
    desc += "  11-12: nearest_teammate position\n"
    desc += "  13: nearest_teammate_dist\n\n"
    
    desc += "Game Context (indices 14-19):\n"
    desc += "  14: possession (0/1)\n"
    desc += "  15: attack_mode (0/1)\n"
    desc += "  16: distance_to_goal\n"
    desc += "  17: angle_to_goal\n"
    desc += "  18: set_piece_flag (0/1)\n"
    desc += "  19: time_remaining\n\n"
    
    desc += f"Action Space (Size: {NUM_ACTIONS}):\n"
    for action_id, action_name in ACTION_SPACE.items():
        desc += f"  {action_id}: {action_name}\n"
    
    return desc

if __name__ == "__main__":
    # Test the schema
    print(get_feature_description())
    
    # Test feature vector creation
    features = create_empty_feature_vector()
    print(f"\nEmpty feature vector shape: {features.shape}")
    print(f"Valid: {validate_feature_vector(features)}")
    
    # Test action mapping
    print("\nAction mappings:")
    for i in range(NUM_ACTIONS):
        print(f"  {i} -> {get_action_name(i)}")
