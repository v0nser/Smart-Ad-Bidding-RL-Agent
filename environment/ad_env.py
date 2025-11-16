"""
Custom RL environment for ad-bidding simulation.
Simulates user interactions with different ads based on demographics and context.
"""

import numpy as np
from typing import Dict, Tuple, Any
from utils.encode_state import StateEncoder

class AdBiddingEnvironment:
    """
    Custom RL environment for ad-bidding optimization.
    
    State: User demographics + context (age_group, location, time_of_day)
    Actions: Which ad to show (0=Ad_A, 1=Ad_B, 2=Ad_C)
    Rewards: +1 for click, 0 for no click
    """
    
    def __init__(self, seed: int = None):
        """Initialize the ad-bidding environment."""
        if seed is not None:
            np.random.seed(seed)
            
        self.encoder = StateEncoder()
        self.action_names = ["show_ad_A", "show_ad_B", "show_ad_C"]
        self.num_actions = len(self.action_names)
        
        # Define click-through rates for each ad based on state
        # These probabilities simulate real-world ad performance
        self._setup_ctr_probabilities()
        
        # Current state
        self.current_state = None
        self.episode_step = 0
        self.max_episode_steps = 100
        
    def _setup_ctr_probabilities(self):
        """
        Setup click-through rate probabilities for each (state, action) pair.
        Different ads perform better for different user segments.
        """
        # Initialize CTR matrix: [state_idx][action_idx] -> probability
        self.ctr_matrix = np.zeros((self.encoder.state_size, self.num_actions))
        
        # Define base CTR ranges for each ad
        # Ad A: 1-3% CTR (conservative, broad appeal)
        # Ad B: 4-7% CTR (premium, targeted)  
        # Ad C: 2-5% CTR (moderate, versatile)
        
        for state_idx in range(self.encoder.state_size):
            state = self.encoder.decode_state(state_idx)
            
            # Ad A probabilities (1-3%)
            base_a = 0.02  # 2% base
            if state['user_age_group'] == 'senior':
                base_a += 0.005  # Seniors prefer Ad A
            if state['time_of_day'] == 'morning':
                base_a += 0.003  # Morning boost
                
            # Ad B probabilities (4-7%)  
            base_b = 0.055  # 5.5% base
            if state['user_age_group'] == 'adult':
                base_b += 0.01   # Adults prefer Ad B
            if state['user_location'] == 'urban':
                base_b += 0.008  # Urban boost
            if state['time_of_day'] == 'night':
                base_b += 0.005  # Night boost
                
            # Ad C probabilities (2-5%)
            base_c = 0.035  # 3.5% base  
            if state['user_age_group'] == 'teen':
                base_c += 0.01   # Teens prefer Ad C
            if state['user_location'] == 'suburban':
                base_c += 0.005  # Suburban boost
            if state['time_of_day'] == 'afternoon':
                base_c += 0.007  # Afternoon boost
                
            # Ensure probabilities stay within realistic bounds
            self.ctr_matrix[state_idx] = [
                np.clip(base_a, 0.01, 0.03),  # Ad A: 1-3%
                np.clip(base_b, 0.04, 0.07),  # Ad B: 4-7%
                np.clip(base_c, 0.02, 0.05)   # Ad C: 2-5%
            ]
    
    def reset(self) -> Dict[str, str]:
        """
        Reset environment to initial state.
        
        Returns:
            Initial state dictionary
        """
        self.current_state = self.encoder.get_random_state()
        self.episode_step = 0
        return self.current_state.copy()
    
    def step(self, action: int) -> Tuple[Dict[str, str], float, bool, Dict[str, Any]]:
        """
        Execute one step in the environment.
        
        Args:
            action: Integer action (0, 1, or 2)
            
        Returns:
            Tuple of (next_state, reward, done, info)
        """
        if action not in range(self.num_actions):
            raise ValueError(f"Invalid action {action}. Must be 0, 1, or 2.")
            
        # Get current state index
        state_idx = self.encoder.encode_state(self.current_state)
        
        # Determine if user clicks based on CTR probability
        click_probability = self.ctr_matrix[state_idx, action]
        clicked = np.random.random() < click_probability
        
        # Calculate reward
        reward = 1.0 if clicked else 0.0
        
        # Generate next state (new user)
        next_state = self.encoder.get_random_state()
        
        # Update episode tracking
        self.episode_step += 1
        done = self.episode_step >= self.max_episode_steps
        
        # Info dictionary
        info = {
            'clicked': clicked,
            'click_probability': click_probability,
            'action_name': self.action_names[action],
            'episode_step': self.episode_step
        }
        
        # Update current state
        self.current_state = next_state
        
        return next_state.copy(), reward, done, info
    
    def get_state_action_value(self, state: Dict[str, str], action: int) -> float:
        """
        Get the true expected value for a state-action pair.
        Used for evaluation and debugging.
        
        Args:
            state: State dictionary
            action: Action integer
            
        Returns:
            Expected reward (click probability)
        """
        state_idx = self.encoder.encode_state(state)
        return self.ctr_matrix[state_idx, action]
    
    def get_optimal_action(self, state: Dict[str, str]) -> int:
        """
        Get the optimal action for a given state.
        
        Args:
            state: State dictionary
            
        Returns:
            Optimal action integer
        """
        state_idx = self.encoder.encode_state(state)
        return np.argmax(self.ctr_matrix[state_idx])
    
    def render(self, mode: str = 'human') -> None:
        """
        Render current environment state.
        
        Args:
            mode: Rendering mode ('human' for console output)
        """
        if mode == 'human':
            print(f"Current State: {self.current_state}")
            print(f"Episode Step: {self.episode_step}/{self.max_episode_steps}")
            
            # Show CTR for current state
            state_idx = self.encoder.encode_state(self.current_state)
            print("Click Probabilities:")
            for i, action_name in enumerate(self.action_names):
                ctr = self.ctr_matrix[state_idx, i]
                print(f"  {action_name}: {ctr:.1%}")
    
    def close(self) -> None:
        """Clean up environment resources."""
        pass