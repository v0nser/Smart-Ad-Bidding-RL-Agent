"""
FastAPI server for ad recommendation using trained RL agent.
Provides REST API endpoints for getting ad recommendations.
"""

import os
import sys
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, validator
from typing import Dict, Optional

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.q_learning import QLearningAgent
from utils.encode_state import StateEncoder

# Initialize FastAPI app
app = FastAPI(
    title="Smart Ad-Bidding RL API",
    description="REST API for getting ad recommendations using a trained RL agent",
    version="1.0.0"
)

# Global variables for model and encoder
agent: Optional[QLearningAgent] = None
encoder: Optional[StateEncoder] = None
action_names = ["show_ad_A", "show_ad_B", "show_ad_C"]

class UserRequest(BaseModel):
    """Request model for user demographics and context."""
    user_age_group: str
    user_location: str
    time_of_day: str
    
    @validator('user_age_group')
    def validate_age_group(cls, v):
        valid_ages = ["teen", "adult", "senior"]
        if v not in valid_ages:
            raise ValueError(f'user_age_group must be one of {valid_ages}')
        return v
    
    @validator('user_location')
    def validate_location(cls, v):
        valid_locations = ["urban", "suburban", "rural"]
        if v not in valid_locations:
            raise ValueError(f'user_location must be one of {valid_locations}')
        return v
    
    @validator('time_of_day')
    def validate_time(cls, v):
        valid_times = ["morning", "afternoon", "night"]
        if v not in valid_times:
            raise ValueError(f'time_of_day must be one of {valid_times}')
        return v

class RecommendationResponse(BaseModel):
    """Response model for ad recommendations."""
    recommended_ad: str
    action_id: int
    confidence: float
    state_info: Dict[str, str]

def load_model():
    """Load the trained RL model."""
    global agent, encoder
    
    model_path = 'models/qtable.npy'
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Trained model not found at {model_path}. "
            "Please run training/train_agent.py first."
        )
    
    # Initialize encoder
    encoder = StateEncoder()
    
    # Initialize and load agent
    agent = QLearningAgent(
        state_size=encoder.state_size,
        action_size=3
    )
    agent.load_model(model_path)
    
    print(f"✓ Model loaded successfully from {model_path}")
    print(f"✓ Training episodes: {agent.training_stats['episodes']}")

@app.on_event("startup")
async def startup_event():
    """Load model when API starts."""
    try:
        load_model()
        print("✓ API server ready!")
    except Exception as e:
        print(f"✗ Failed to load model: {e}")
        print("Please run training/train_agent.py first to train the model.")

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Smart Ad-Bidding RL API",
        "version": "1.0.0",
        "status": "ready" if agent is not None else "model_not_loaded",
        "endpoints": {
            "get_recommendation": "POST /get-recommendation",
            "health": "GET /health",
            "model_info": "GET /model-info"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": agent is not None,
        "timestamp": "2024-01-01T00:00:00Z"  # In real app, use actual timestamp
    }

@app.get("/model-info")
async def model_info():
    """Get information about the loaded model."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    stats = agent.training_stats
    return {
        "model_type": "Q-Learning",
        "state_size": agent.state_size,
        "action_size": agent.action_size,
        "training_episodes": stats['episodes'],
        "total_training_reward": stats['total_reward'],
        "current_epsilon": agent.epsilon,
        "learning_rate": agent.learning_rate,
        "discount_factor": agent.discount_factor,
        "actions": {i: name for i, name in enumerate(action_names)}
    }

@app.post("/get-recommendation", response_model=RecommendationResponse)
async def get_recommendation(request: UserRequest):
    """
    Get ad recommendation for a user.
    
    Args:
        request: User demographics and context
        
    Returns:
        Recommended ad with confidence score
    """
    if agent is None or encoder is None:
        raise HTTPException(
            status_code=503, 
            detail="Model not loaded. Please check server logs."
        )
    
    try:
        # Convert request to state dictionary
        state = {
            'user_age_group': request.user_age_group,
            'user_location': request.user_location,
            'time_of_day': request.time_of_day
        }
        
        # Validate state
        if not encoder.validate_state(state):
            raise HTTPException(status_code=400, detail="Invalid state values")
        
        # Get recommendation from agent (no exploration)
        action = agent.get_action(state, training=False)
        
        # Calculate confidence based on Q-values
        state_idx = encoder.encode_state(state)
        q_values = agent.q_table[state_idx]
        
        # Softmax for confidence calculation
        exp_q = np.exp(q_values - np.max(q_values))  # Numerical stability
        softmax_probs = exp_q / np.sum(exp_q)
        confidence = float(softmax_probs[action])
        
        # Create response
        response = RecommendationResponse(
            recommended_ad=action_names[action],
            action_id=int(action),
            confidence=confidence,
            state_info=state
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/batch-recommendations")
async def batch_recommendations(requests: list[UserRequest]):
    """
    Get recommendations for multiple users.
    
    Args:
        requests: List of user requests
        
    Returns:
        List of recommendations
    """
    if agent is None or encoder is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if len(requests) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 requests per batch")
    
    recommendations = []
    
    for req in requests:
        try:
            state = {
                'user_age_group': req.user_age_group,
                'user_location': req.user_location,
                'time_of_day': req.time_of_day
            }
            
            action = agent.get_action(state, training=False)
            state_idx = encoder.encode_state(state)
            q_values = agent.q_table[state_idx]
            
            exp_q = np.exp(q_values - np.max(q_values))
            softmax_probs = exp_q / np.sum(exp_q)
            confidence = float(softmax_probs[action])
            
            recommendations.append({
                "recommended_ad": action_names[action],
                "action_id": int(action),
                "confidence": confidence,
                "state_info": state
            })
            
        except Exception as e:
            recommendations.append({
                "error": f"Failed to process request: {str(e)}",
                "state_info": req.dict()
            })
    
    return {"recommendations": recommendations}

@app.get("/policy")
async def get_policy():
    """
    Get the complete learned policy for all states.
    
    Returns:
        Policy mapping for all possible states
    """
    if agent is None or encoder is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    policy_data = []
    
    for state_idx in range(encoder.state_size):
        state = encoder.decode_state(state_idx)
        action = agent.get_policy()[state_idx]
        state_value = agent.get_state_values()[state_idx]
        
        policy_data.append({
            "state": state,
            "state_index": state_idx,
            "recommended_action": action_names[action],
            "action_id": int(action),
            "state_value": float(state_value)
        })
    
    return {
        "policy": policy_data,
        "total_states": encoder.state_size
    }

if __name__ == "__main__":
    import uvicorn
    
    print("Starting Smart Ad-Bidding RL API server...")
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )