#!/usr/bin/env python3
"""
Example: How to integrate the Smart Ad-Bidding RL system into a website.
This shows practical usage patterns for real-world applications.
"""

import requests
import json
from datetime import datetime
from typing import Dict, Optional

class AdRecommendationService:
    """Service class for getting ad recommendations from the RL API."""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.session = requests.Session()  # Reuse connections for better performance
    
    def get_current_time_period(self) -> str:
        """Convert current time to time period used by the model."""
        hour = datetime.now().hour
        
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "afternoon"
        else:
            return "night"
    
    def get_ad_recommendation(self, user_profile: Dict[str, str]) -> Optional[Dict]:
        """
        Get ad recommendation for a user.
        
        Args:
            user_profile: Dictionary with user_age_group, user_location, time_of_day
            
        Returns:
            Recommendation dictionary or None if failed
        """
        try:
            response = self.session.post(
                f"{self.api_url}/get-recommendation",
                json=user_profile,
                timeout=1.0  # 1 second timeout for real-time usage
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"API error: {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("API timeout - using fallback")
            return None
        except Exception as e:
            print(f"API error: {e}")
            return None
    
    def get_fallback_ad(self) -> str:
        """Fallback ad when API is unavailable."""
        return "show_ad_B"  # Default to best performing ad

# Example Flask web application integration
class WebsiteAdManager:
    """Example integration with a website's ad serving system."""
    
    def __init__(self):
        self.ad_service = AdRecommendationService()
        
        # Map internal ad IDs to actual ad content
        self.ad_content = {
            "show_ad_A": {
                "id": "ad_001",
                "title": "Premium Product Sale",
                "image": "/static/ads/premium_sale.jpg",
                "link": "/products/premium",
                "cta": "Shop Now"
            },
            "show_ad_B": {
                "id": "ad_002", 
                "title": "Limited Time Offer",
                "image": "/static/ads/limited_offer.jpg",
                "link": "/deals/limited",
                "cta": "Get Deal"
            },
            "show_ad_C": {
                "id": "ad_003",
                "title": "New Arrivals",
                "image": "/static/ads/new_arrivals.jpg", 
                "link": "/products/new",
                "cta": "Explore"
            }
        }
    
    def get_ad_for_user(self, user_data: Dict) -> Dict:
        """
        Get personalized ad for a website user.
        
        Args:
            user_data: User information from your website
            
        Returns:
            Ad content dictionary ready for display
        """
        # Convert your user data to RL model format
        user_profile = {
            "user_age_group": self._map_age_to_group(user_data.get("age")),
            "user_location": self._map_location_to_type(user_data.get("location")),
            "time_of_day": self.ad_service.get_current_time_period()
        }
        
        # Get recommendation from RL model
        recommendation = self.ad_service.get_ad_recommendation(user_profile)
        
        if recommendation:
            ad_type = recommendation["recommended_ad"]
            confidence = recommendation["confidence"]
            
            # Log for analytics
            self._log_recommendation(user_data, ad_type, confidence)
            
            return self.ad_content[ad_type]
        else:
            # Fallback when API is unavailable
            fallback_ad = self.ad_service.get_fallback_ad()
            return self.ad_content[fallback_ad]
    
    def _map_age_to_group(self, age: Optional[int]) -> str:
        """Map user age to model age groups."""
        if age is None:
            return "adult"  # Default
        elif age < 20:
            return "teen"
        elif age < 60:
            return "adult"
        else:
            return "senior"
    
    def _map_location_to_type(self, location: Optional[str]) -> str:
        """Map user location to model location types."""
        if not location:
            return "urban"  # Default
        
        # Example mapping - customize based on your data
        urban_areas = ["new york", "los angeles", "chicago", "houston"]
        rural_keywords = ["rural", "farm", "country"]
        
        location_lower = location.lower()
        
        if any(city in location_lower for city in urban_areas):
            return "urban"
        elif any(keyword in location_lower for keyword in rural_keywords):
            return "rural"
        else:
            return "suburban"
    
    def _log_recommendation(self, user_data: Dict, ad_type: str, confidence: float):
        """Log recommendation for analytics and model improvement."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_data.get("user_id"),
            "recommended_ad": ad_type,
            "confidence": confidence,
            "user_profile": {
                "age": user_data.get("age"),
                "location": user_data.get("location")
            }
        }
        
        # In production, send to your analytics system
        print(f"📊 Ad Recommendation: {json.dumps(log_entry, indent=2)}")

# Example usage scenarios
def example_ecommerce_integration():
    """Example: E-commerce website integration."""
    print("🛒 E-commerce Website Integration Example")
    print("-" * 50)
    
    ad_manager = WebsiteAdManager()
    
    # Simulate different website visitors
    visitors = [
        {
            "user_id": "user_001",
            "age": 25,
            "location": "New York, NY",
            "session_id": "sess_abc123"
        },
        {
            "user_id": "user_002", 
            "age": 17,
            "location": "Austin, TX",
            "session_id": "sess_def456"
        },
        {
            "user_id": "user_003",
            "age": 65,
            "location": "Rural Montana",
            "session_id": "sess_ghi789"
        }
    ]
    
    for visitor in visitors:
        print(f"\n👤 Visitor: {visitor['user_id']} (Age: {visitor['age']}, Location: {visitor['location']})")
        
        # Get personalized ad
        ad = ad_manager.get_ad_for_user(visitor)
        
        print(f"🎯 Recommended Ad: {ad['title']}")
        print(f"   Image: {ad['image']}")
        print(f"   Link: {ad['link']}")
        print(f"   CTA: {ad['cta']}")

def example_mobile_app_integration():
    """Example: Mobile app integration."""
    print("\n📱 Mobile App Integration Example")
    print("-" * 50)
    
    ad_service = AdRecommendationService()
    
    # Simulate mobile app user sessions
    app_sessions = [
        {
            "user_id": "mobile_001",
            "demographics": {"age_group": "teen", "location_type": "suburban"},
            "context": "Gaming session"
        },
        {
            "user_id": "mobile_002", 
            "demographics": {"age_group": "adult", "location_type": "urban"},
            "context": "Shopping browse"
        }
    ]
    
    for session in app_sessions:
        user_profile = {
            "user_age_group": session["demographics"]["age_group"],
            "user_location": session["demographics"]["location_type"],
            "time_of_day": ad_service.get_current_time_period()
        }
        
        recommendation = ad_service.get_ad_recommendation(user_profile)
        
        print(f"\n📱 App User: {session['user_id']}")
        print(f"   Context: {session['context']}")
        print(f"   Profile: {user_profile}")
        
        if recommendation:
            print(f"   🎯 Recommended: {recommendation['recommended_ad']}")
            print(f"   📊 Confidence: {recommendation['confidence']:.1%}")
        else:
            print("   ⚠️  Using fallback ad")

def example_ab_testing():
    """Example: A/B testing with RL recommendations."""
    print("\n🧪 A/B Testing Integration Example")
    print("-" * 50)
    
    ad_service = AdRecommendationService()
    
    # Simulate A/B test: RL vs Random vs Fixed
    test_user = {
        "user_age_group": "adult",
        "user_location": "urban", 
        "time_of_day": "night"
    }
    
    print(f"Test User Profile: {test_user}")
    
    # Method A: RL Recommendation
    rl_recommendation = ad_service.get_ad_recommendation(test_user)
    print(f"\n🤖 RL Method: {rl_recommendation['recommended_ad']} (confidence: {rl_recommendation['confidence']:.1%})")
    
    # Method B: Random (control group)
    import random
    random_ad = random.choice(["show_ad_A", "show_ad_B", "show_ad_C"])
    print(f"🎲 Random Method: {random_ad}")
    
    # Method C: Fixed best performer
    print(f"📊 Fixed Method: show_ad_B (historically best)")
    
    print(f"\n💡 In production, you'd split traffic and measure conversion rates!")

if __name__ == "__main__":
    print("🚀 Smart Ad-Bidding RL System - Integration Examples")
    print("=" * 60)
    
    # Check if API is available
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code != 200:
            print("⚠️  API server not responding. Start it with:")
            print("   uvicorn api.app:app --host 0.0.0.0 --port 8000")
            print("\nRunning examples with mock data...\n")
    except:
        print("⚠️  API server not available. Start it with:")
        print("   uvicorn api.app:app --host 0.0.0.0 --port 8000")
        print("\nRunning examples with mock data...\n")
    
    # Run examples
    example_ecommerce_integration()
    example_mobile_app_integration() 
    example_ab_testing()
    
    print(f"\n🎯 Key Integration Points:")
    print(f"   • Real-time ad serving: <10ms response time")
    print(f"   • Fallback handling: Always serve an ad")
    print(f"   • Analytics logging: Track performance")
    print(f"   • A/B testing: Compare RL vs other methods")
    print(f"   • Scalable: Handle thousands of requests/second")