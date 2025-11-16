"""
State encoding utilities for the ad-bidding RL environment.
Converts categorical state variables to numerical indices.
"""

import numpy as np
from typing import Dict, Tuple, Union

class StateEncoder:
    """Encodes and decodes states for the ad-bidding environment."""
    
    def __init__(self):
        self.age_groups = ["teen", "adult", "senior"]
        self.locations = ["urban", "suburban", "rural"] 
        self.times = ["morning", "afternoon", "night"]
        
        # Create mappings
        self.age_to_idx = {age: i for i, age in enumerate(self.age_groups)}
        self.location_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        self.time_to_idx = {time: i for i, time in enumerate(self.times)}
        
        # Reverse mappings
        self.idx_to_age = {i: age for age, i in self.age_to_idx.items()}
        self.idx_to_location = {i: loc for loc, i in self.location_to_idx.items()}
        self.idx_to_time = {i: time for time, i in self.time_to_idx.items()}
        
        # State space size
        self.state_size = len(self.age_groups) * len(self.locations) * len(self.times)
    
    def encode_state(self, state: Dict[str, str]) -> int:
        """
        Convert state dictionary to single integer index.
        
        Args:
            state: Dictionary with keys 'user_age_group', 'user_location', 'time_of_day'
            
        Returns:
            Integer state index (0 to 26)
        """
        age_idx = self.age_to_idx[state['user_age_group']]
        location_idx = self.location_to_idx[state['user_location']]
        time_idx = self.time_to_idx[state['time_of_day']]
        
        # Convert 3D coordinates to 1D index
        state_idx = age_idx * len(self.locations) * len(self.times) + \
                   location_idx * len(self.times) + \
                   time_idx
        
        return state_idx
    
    def decode_state(self, state_idx: int) -> Dict[str, str]:
        """
        Convert integer state index back to state dictionary.
        
        Args:
            state_idx: Integer state index (0 to 26)
            
        Returns:
            Dictionary with state variables
        """
        # Convert 1D index back to 3D coordinates
        time_idx = state_idx % len(self.times)
        location_idx = (state_idx // len(self.times)) % len(self.locations)
        age_idx = state_idx // (len(self.locations) * len(self.times))
        
        return {
            'user_age_group': self.idx_to_age[age_idx],
            'user_location': self.idx_to_location[location_idx], 
            'time_of_day': self.idx_to_time[time_idx]
        }
    
    def get_random_state(self) -> Dict[str, str]:
        """Generate a random valid state."""
        return {
            'user_age_group': np.random.choice(self.age_groups),
            'user_location': np.random.choice(self.locations),
            'time_of_day': np.random.choice(self.times)
        }
    
    def validate_state(self, state: Dict[str, str]) -> bool:
        """Validate that state contains valid values."""
        required_keys = ['user_age_group', 'user_location', 'time_of_day']
        
        if not all(key in state for key in required_keys):
            return False
            
        if state['user_age_group'] not in self.age_groups:
            return False
        if state['user_location'] not in self.locations:
            return False
        if state['time_of_day'] not in self.times:
            return False
            
        return True