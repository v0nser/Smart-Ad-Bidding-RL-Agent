"""
Q-Learning agent for ad-bidding optimization.
Implements tabular Q-learning with epsilon-greedy exploration.
"""

import numpy as np
from typing import Dict, Tuple, Optional
from utils.encode_state import StateEncoder

class QLearningAgent:
    """
    Q-Learning agent that learns optimal ad selection policy.
    
    Uses tabular Q-learning with:
    - Epsilon-greedy exploration
    - Decaying exploration rate
    - Configurable learning parameters
    """
    
    def __init__(
        self,
        state_size: int,
        action_size: int,
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 1.0,
        epsilon_min: float = 0.01,
        epsilon_decay: float = 0.995
    ):
        """
        Initialize Q-Learning agent.
        
        Args:
            state_size: Number of possible states
            action_size: Number of possible actions
            learning_rate: Learning rate (alpha)
            discount_factor: Discount factor (gamma)
            epsilon: Initial exploration rate
            epsilon_min: Minimum exploration rate
            epsilon_decay: Exploration decay rate per episode
        """
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        
        # Initialize Q-table with small random values
        self.q_table = np.random.uniform(
            low=0, high=0.01, 
            size=(state_size, action_size)
        )
        
        # State encoder for converting states
        self.encoder = StateEncoder()
        
        # Training statistics
        self.training_stats = {
            'episodes': 0,
            'total_reward': 0,
            'episode_rewards': [],
            'epsilon_history': [],
            'q_value_changes': []
        }
    
    def get_action(self, state: Dict[str, str], training: bool = True) -> int:
        """
        Select action using epsilon-greedy policy.
        
        Args:
            state: Current state dictionary
            training: Whether in training mode (affects exploration)
            
        Returns:
            Selected action integer
        """
        state_idx = self.encoder.encode_state(state)
        
        # Epsilon-greedy action selection
        if training and np.random.random() < self.epsilon:
            # Explore: random action
            return np.random.randint(self.action_size)
        else:
            # Exploit: best known action
            return np.argmax(self.q_table[state_idx])
    
    def update_q_value(
        self, 
        state: Dict[str, str], 
        action: int, 
        reward: float, 
        next_state: Dict[str, str], 
        done: bool
    ) -> float:
        """
        Update Q-value using Bellman equation.
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state
            done: Whether episode is done
            
        Returns:
            Q-value change (for monitoring convergence)
        """
        state_idx = self.encoder.encode_state(state)
        next_state_idx = self.encoder.encode_state(next_state)
        
        # Current Q-value
        current_q = self.q_table[state_idx, action]
        
        # Calculate target Q-value
        if done:
            target_q = reward
        else:
            # Q(s,a) = r + γ * max(Q(s',a'))
            target_q = reward + self.discount_factor * np.max(self.q_table[next_state_idx])
        
        # Update Q-value with learning rate
        new_q = current_q + self.learning_rate * (target_q - current_q)
        self.q_table[state_idx, action] = new_q
        
        # Return change in Q-value for monitoring
        return abs(new_q - current_q)
    
    def decay_epsilon(self) -> None:
        """Decay exploration rate after each episode."""
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
            self.epsilon = max(self.epsilon_min, self.epsilon)
    
    def train_episode(self, env, max_steps: int = 100) -> Dict[str, float]:
        """
        Train agent for one episode.
        
        Args:
            env: Environment instance
            max_steps: Maximum steps per episode
            
        Returns:
            Episode statistics
        """
        state = env.reset()
        total_reward = 0
        steps = 0
        q_changes = []
        
        for step in range(max_steps):
            # Select and execute action
            action = self.get_action(state, training=True)
            next_state, reward, done, info = env.step(action)
            
            # Update Q-value
            q_change = self.update_q_value(state, action, reward, next_state, done)
            q_changes.append(q_change)
            
            # Update tracking
            total_reward += reward
            steps += 1
            state = next_state
            
            if done:
                break
        
        # Decay exploration rate
        self.decay_epsilon()
        
        # Update training statistics
        self.training_stats['episodes'] += 1
        self.training_stats['total_reward'] += total_reward
        self.training_stats['episode_rewards'].append(total_reward)
        self.training_stats['epsilon_history'].append(self.epsilon)
        self.training_stats['q_value_changes'].append(np.mean(q_changes))
        
        return {
            'episode_reward': total_reward,
            'steps': steps,
            'epsilon': self.epsilon,
            'avg_q_change': np.mean(q_changes),
            'success_rate': total_reward / steps if steps > 0 else 0
        }
    
    def evaluate(self, env, num_episodes: int = 100) -> Dict[str, float]:
        """
        Evaluate agent performance without exploration.
        
        Args:
            env: Environment instance
            num_episodes: Number of evaluation episodes
            
        Returns:
            Evaluation metrics
        """
        total_rewards = []
        success_rates = []
        
        for _ in range(num_episodes):
            state = env.reset()
            episode_reward = 0
            steps = 0
            
            for _ in range(100):  # Max steps per episode
                action = self.get_action(state, training=False)
                next_state, reward, done, info = env.step(action)
                
                episode_reward += reward
                steps += 1
                state = next_state
                
                if done:
                    break
            
            total_rewards.append(episode_reward)
            success_rates.append(episode_reward / steps if steps > 0 else 0)
        
        return {
            'avg_reward': np.mean(total_rewards),
            'std_reward': np.std(total_rewards),
            'avg_success_rate': np.mean(success_rates),
            'std_success_rate': np.std(success_rates)
        }
    
    def get_policy(self) -> np.ndarray:
        """
        Get current policy (best action for each state).
        
        Returns:
            Array of best actions for each state
        """
        return np.argmax(self.q_table, axis=1)
    
    def get_state_values(self) -> np.ndarray:
        """
        Get state values (max Q-value for each state).
        
        Returns:
            Array of state values
        """
        return np.max(self.q_table, axis=1)
    
    def save_model(self, filepath: str) -> None:
        """
        Save Q-table and agent parameters.
        
        Args:
            filepath: Path to save the model
        """
        model_data = {
            'q_table': self.q_table,
            'state_size': self.state_size,
            'action_size': self.action_size,
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor,
            'epsilon': self.epsilon,
            'epsilon_min': self.epsilon_min,
            'epsilon_decay': self.epsilon_decay,
            'training_stats': self.training_stats
        }
        np.save(filepath, model_data)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load Q-table and agent parameters.
        
        Args:
            filepath: Path to load the model from
        """
        model_data = np.load(filepath, allow_pickle=True).item()
        
        self.q_table = model_data['q_table']
        self.state_size = model_data['state_size']
        self.action_size = model_data['action_size']
        self.learning_rate = model_data['learning_rate']
        self.discount_factor = model_data['discount_factor']
        self.epsilon = model_data['epsilon']
        self.epsilon_min = model_data['epsilon_min']
        self.epsilon_decay = model_data['epsilon_decay']
        self.training_stats = model_data['training_stats']
        
        print(f"Model loaded from {filepath}")
    
    def print_stats(self) -> None:
        """Print training statistics."""
        stats = self.training_stats
        if stats['episodes'] > 0:
            print(f"\nTraining Statistics:")
            print(f"Episodes: {stats['episodes']}")
            print(f"Total Reward: {stats['total_reward']:.2f}")
            print(f"Average Reward: {stats['total_reward']/stats['episodes']:.2f}")
            print(f"Current Epsilon: {self.epsilon:.4f}")
            
            if len(stats['episode_rewards']) >= 100:
                recent_avg = np.mean(stats['episode_rewards'][-100:])
                print(f"Recent 100 Episodes Avg: {recent_avg:.2f}")
        else:
            print("No training statistics available.")