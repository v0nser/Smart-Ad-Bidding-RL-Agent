"""
Training script for the Q-Learning ad-bidding agent.
Trains the agent and saves the learned Q-table.
"""

import os
import sys
import numpy as np
from typing import List, Dict

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from environment.ad_env import AdBiddingEnvironment
from agent.q_learning import QLearningAgent
from utils.encode_state import StateEncoder

def plot_training_metrics(agent: QLearningAgent, save_path: str = None) -> None:
    """
    Print training metrics summary (plotting disabled for compatibility).
    
    Args:
        agent: Trained Q-learning agent
        save_path: Optional path to save the plot (unused)
    """
    stats = agent.training_stats
    
    if len(stats['episode_rewards']) == 0:
        print("No training data available.")
        return
    
    print("\n" + "="*50)
    print("TRAINING METRICS SUMMARY")
    print("="*50)
    
    # Episode rewards summary
    rewards = stats['episode_rewards']
    print(f"Total Episodes: {len(rewards)}")
    print(f"Total Reward: {sum(rewards):.2f}")
    print(f"Average Reward: {np.mean(rewards):.2f}")
    print(f"Best Episode: {max(rewards):.2f}")
    print(f"Final 100 Episodes Avg: {np.mean(rewards[-100:]):.2f}")
    
    # Epsilon progression
    if stats['epsilon_history']:
        print(f"Initial Epsilon: {stats['epsilon_history'][0]:.4f}")
        print(f"Final Epsilon: {stats['epsilon_history'][-1]:.4f}")
    
    # Convergence indicator
    if stats['q_value_changes']:
        print(f"Average Q-Value Change: {np.mean(stats['q_value_changes']):.6f}")
        print(f"Final Q-Value Change: {stats['q_value_changes'][-1]:.6f}")
    
    print("="*50)

def evaluate_final_policy(agent: QLearningAgent, env: AdBiddingEnvironment) -> None:
    """
    Evaluate and display the final learned policy.
    
    Args:
        agent: Trained Q-learning agent
        env: Environment instance
    """
    print("\n" + "="*60)
    print("FINAL POLICY EVALUATION")
    print("="*60)
    
    encoder = StateEncoder()
    
    # Get policy for all states
    policy = agent.get_policy()
    state_values = agent.get_state_values()
    
    print(f"\nLearned Policy (Best Action for Each State):")
    print("-" * 50)
    
    action_names = ["Ad_A", "Ad_B", "Ad_C"]
    
    for state_idx in range(encoder.state_size):
        state = encoder.decode_state(state_idx)
        best_action = policy[state_idx]
        state_value = state_values[state_idx]
        
        # Get true optimal action for comparison
        true_optimal = env.get_optimal_action(state)
        is_optimal = "✓" if best_action == true_optimal else "✗"
        
        print(f"State: {state['user_age_group']:6} | {state['user_location']:8} | "
              f"{state['time_of_day']:9} → {action_names[best_action]} "
              f"(Value: {state_value:.3f}) {is_optimal}")
    
    # Calculate policy accuracy
    correct_actions = sum(1 for i in range(encoder.state_size) 
                         if policy[i] == env.get_optimal_action(encoder.decode_state(i)))
    accuracy = correct_actions / encoder.state_size
    
    print(f"\nPolicy Accuracy: {accuracy:.1%} ({correct_actions}/{encoder.state_size} states correct)")
    
    # Evaluate performance
    eval_results = agent.evaluate(env, num_episodes=1000)
    print(f"\nEvaluation Results (1000 episodes, no exploration):")
    print(f"Average Reward: {eval_results['avg_reward']:.2f} ± {eval_results['std_reward']:.2f}")
    print(f"Average Success Rate: {eval_results['avg_success_rate']:.1%} ± {eval_results['std_success_rate']:.1%}")

def main():
    """Main training function."""
    print("="*60)
    print("SMART AD-BIDDING RL AGENT TRAINING")
    print("="*60)
    
    # Training parameters
    NUM_EPISODES = 10000
    EVAL_INTERVAL = 1000
    SAVE_PLOTS = True
    
    # Initialize environment and agent
    print("\nInitializing environment and agent...")
    env = AdBiddingEnvironment(seed=42)
    encoder = StateEncoder()
    
    agent = QLearningAgent(
        state_size=encoder.state_size,
        action_size=3,
        learning_rate=0.1,
        discount_factor=0.95,
        epsilon=1.0,
        epsilon_min=0.01,
        epsilon_decay=0.995
    )
    
    print(f"Environment: {encoder.state_size} states, {agent.action_size} actions")
    print(f"Training for {NUM_EPISODES} episodes...")
    
    # Training loop
    episode_rewards = []
    
    for episode in range(1, NUM_EPISODES + 1):
        # Train one episode
        episode_stats = agent.train_episode(env)
        episode_rewards.append(episode_stats['episode_reward'])
        
        # Print progress
        if episode % EVAL_INTERVAL == 0:
            recent_avg = np.mean(episode_rewards[-EVAL_INTERVAL:])
            print(f"Episode {episode:5d} | "
                  f"Recent Avg Reward: {recent_avg:5.2f} | "
                  f"Epsilon: {agent.epsilon:.4f} | "
                  f"Success Rate: {episode_stats['success_rate']:.1%}")
    
    print(f"\nTraining completed! Total episodes: {NUM_EPISODES}")
    
    # Print final statistics
    agent.print_stats()
    
    # Evaluate final policy
    evaluate_final_policy(agent, env)
    
    # Create models directory if it doesn't exist
    os.makedirs('models', exist_ok=True)
    
    # Save the trained model
    model_path = 'models/qtable.npy'
    agent.save_model(model_path)
    
    # Show training metrics
    plot_training_metrics(agent)
    
    print(f"\n✓ Training complete!")
    print(f"✓ Model saved to: {model_path}")
    print(f"✓ Ready to run API server!")

if __name__ == "__main__":
    main()