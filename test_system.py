#!/usr/bin/env python3
"""
Comprehensive testing script for the Smart Ad-Bidding RL system.
Tests all components and demonstrates real-world usage scenarios.
"""

import requests
import json
import time
import sys
from typing import Dict, List

# API Configuration
API_BASE_URL = "http://localhost:8000"

def test_api_health():
    """Test if API server is running and healthy."""
    print("🔍 Testing API Health...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API is healthy and running")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure server is running:")
        print("   uvicorn api.app:app --host 0.0.0.0 --port 8000")
        return False

def test_single_prediction():
    """Test single ad recommendation."""
    print("\n🎯 Testing Single Ad Recommendation...")
    
    test_user = {
        "user_age_group": "adult",
        "user_location": "urban",
        "time_of_day": "night"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/get-recommendation", json=test_user)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Recommendation successful!")
            print(f"   User: {test_user}")
            print(f"   Recommended Ad: {result['recommended_ad']}")
            print(f"   Action ID: {result['action_id']}")
            print(f"   Confidence: {result['confidence']:.3f}")
            return True
        else:
            print(f"❌ Prediction failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_all_user_segments():
    """Test recommendations for all possible user segments."""
    print("\n📊 Testing All User Segments...")
    
    age_groups = ["teen", "adult", "senior"]
    locations = ["urban", "suburban", "rural"]
    times = ["morning", "afternoon", "night"]
    
    results = []
    success_count = 0
    
    for age in age_groups:
        for location in locations:
            for time_period in times:
                user = {
                    "user_age_group": age,
                    "user_location": location,
                    "time_of_day": time_period
                }
                
                try:
                    response = requests.post(f"{API_BASE_URL}/get-recommendation", json=user)
                    if response.status_code == 200:
                        result = response.json()
                        results.append({
                            "user": user,
                            "recommendation": result["recommended_ad"],
                            "confidence": result["confidence"]
                        })
                        success_count += 1
                    else:
                        print(f"❌ Failed for {user}: {response.status_code}")
                        
                except Exception as e:
                    print(f"❌ Error for {user}: {e}")
    
    print(f"✅ Successfully tested {success_count}/27 user segments")
    
    # Analyze results
    ad_counts = {"show_ad_A": 0, "show_ad_B": 0, "show_ad_C": 0}
    for result in results:
        ad_counts[result["recommendation"]] += 1
    
    print(f"\n📈 Ad Distribution:")
    for ad, count in ad_counts.items():
        percentage = (count / len(results)) * 100 if results else 0
        print(f"   {ad}: {count} times ({percentage:.1f}%)")
    
    return results

def test_batch_predictions():
    """Test batch prediction endpoint."""
    print("\n🚀 Testing Batch Predictions...")
    
    batch_users = [
        {"user_age_group": "teen", "user_location": "urban", "time_of_day": "afternoon"},
        {"user_age_group": "adult", "user_location": "suburban", "time_of_day": "night"},
        {"user_age_group": "senior", "user_location": "rural", "time_of_day": "morning"},
        {"user_age_group": "adult", "user_location": "urban", "time_of_day": "morning"},
        {"user_age_group": "teen", "user_location": "rural", "time_of_day": "night"}
    ]
    
    try:
        response = requests.post(f"{API_BASE_URL}/batch-recommendations", json=batch_users)
        
        if response.status_code == 200:
            results = response.json()["recommendations"]
            print(f"✅ Batch prediction successful for {len(results)} users")
            
            for i, result in enumerate(results):
                if "error" not in result:
                    print(f"   User {i+1}: {batch_users[i]} → {result['recommended_ad']}")
                else:
                    print(f"   User {i+1}: Error - {result['error']}")
            return True
        else:
            print(f"❌ Batch prediction failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Batch request failed: {e}")
        return False

def test_model_info():
    """Test model information endpoint."""
    print("\n🧠 Testing Model Information...")
    
    try:
        response = requests.get(f"{API_BASE_URL}/model-info")
        
        if response.status_code == 200:
            info = response.json()
            print("✅ Model information retrieved:")
            print(f"   Model Type: {info['model_type']}")
            print(f"   Training Episodes: {info['training_episodes']:,}")
            print(f"   Total Training Reward: {info['total_training_reward']:,.0f}")
            print(f"   Learning Rate: {info['learning_rate']}")
            print(f"   Current Epsilon: {info['current_epsilon']}")
            return True
        else:
            print(f"❌ Model info failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Model info request failed: {e}")
        return False

def test_performance():
    """Test API response time performance."""
    print("\n⚡ Testing Performance...")
    
    test_user = {
        "user_age_group": "adult",
        "user_location": "urban",
        "time_of_day": "night"
    }
    
    num_requests = 100
    response_times = []
    
    print(f"Making {num_requests} requests...")
    
    for i in range(num_requests):
        start_time = time.time()
        
        try:
            response = requests.post(f"{API_BASE_URL}/get-recommendation", json=test_user)
            end_time = time.time()
            
            if response.status_code == 200:
                response_times.append((end_time - start_time) * 1000)  # Convert to ms
            else:
                print(f"❌ Request {i+1} failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Request {i+1} error: {e}")
    
    if response_times:
        avg_time = sum(response_times) / len(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        
        print(f"✅ Performance Results ({len(response_times)} successful requests):")
        print(f"   Average Response Time: {avg_time:.2f} ms")
        print(f"   Fastest Response: {min_time:.2f} ms")
        print(f"   Slowest Response: {max_time:.2f} ms")
        
        if avg_time < 100:
            print("🚀 Excellent performance! Ready for production.")
        elif avg_time < 500:
            print("✅ Good performance for most applications.")
        else:
            print("⚠️  Consider optimization for high-traffic scenarios.")
            
        return True
    else:
        print("❌ No successful requests for performance testing")
        return False

def test_input_validation():
    """Test API input validation."""
    print("\n🛡️  Testing Input Validation...")
    
    invalid_inputs = [
        {"user_age_group": "invalid", "user_location": "urban", "time_of_day": "night"},
        {"user_age_group": "adult", "user_location": "invalid", "time_of_day": "night"},
        {"user_age_group": "adult", "user_location": "urban", "time_of_day": "invalid"},
        {"user_age_group": "adult", "user_location": "urban"},  # Missing field
        {}  # Empty request
    ]
    
    validation_passed = 0
    
    for i, invalid_input in enumerate(invalid_inputs):
        try:
            response = requests.post(f"{API_BASE_URL}/get-recommendation", json=invalid_input)
            
            if response.status_code == 422:  # Validation error expected
                print(f"✅ Validation test {i+1}: Correctly rejected invalid input")
                validation_passed += 1
            else:
                print(f"❌ Validation test {i+1}: Should have rejected input (got {response.status_code})")
                
        except Exception as e:
            print(f"❌ Validation test {i+1} error: {e}")
    
    print(f"✅ Validation tests passed: {validation_passed}/{len(invalid_inputs)}")
    return validation_passed == len(invalid_inputs)

def run_business_scenario():
    """Simulate a real business scenario."""
    print("\n💼 Business Scenario: E-commerce Site Integration")
    print("Simulating ad recommendations for different customer segments...")
    
    # Simulate different customer scenarios
    scenarios = [
        {
            "name": "Morning Commuter (Urban Adult)",
            "profile": {"user_age_group": "adult", "user_location": "urban", "time_of_day": "morning"},
            "context": "User browsing on mobile during commute"
        },
        {
            "name": "Teen Gamer (Suburban)",
            "profile": {"user_age_group": "teen", "user_location": "suburban", "time_of_day": "afternoon"},
            "context": "After-school browsing session"
        },
        {
            "name": "Senior Shopper (Rural)",
            "profile": {"user_age_group": "senior", "user_location": "rural", "time_of_day": "morning"},
            "context": "Weekend online shopping"
        },
        {
            "name": "Night Owl (Urban Adult)",
            "profile": {"user_age_group": "adult", "user_location": "urban", "time_of_day": "night"},
            "context": "Late night browsing session"
        }
    ]
    
    for scenario in scenarios:
        try:
            response = requests.post(f"{API_BASE_URL}/get-recommendation", json=scenario["profile"])
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n👤 {scenario['name']}")
                print(f"   Context: {scenario['context']}")
                print(f"   Profile: {scenario['profile']}")
                print(f"   🎯 Recommended: {result['recommended_ad']}")
                print(f"   📊 Confidence: {result['confidence']:.1%}")
            else:
                print(f"❌ Failed for {scenario['name']}: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error for {scenario['name']}: {e}")

def main():
    """Run comprehensive system tests."""
    print("🚀 Smart Ad-Bidding RL System - Comprehensive Testing")
    print("=" * 60)
    
    # Check if API is running
    if not test_api_health():
        print("\n❌ API server is not running. Please start it first:")
        print("   uvicorn api.app:app --host 0.0.0.0 --port 8000")
        sys.exit(1)
    
    # Run all tests
    tests = [
        ("Single Prediction", test_single_prediction),
        ("All User Segments", test_all_user_segments),
        ("Batch Predictions", test_batch_predictions),
        ("Model Information", test_model_info),
        ("Performance", test_performance),
        ("Input Validation", test_input_validation)
    ]
    
    passed_tests = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    # Run business scenario
    run_business_scenario()
    
    # Final results
    print(f"\n🏆 Test Results: {passed_tests}/{len(tests)} tests passed")
    
    if passed_tests == len(tests):
        print("🎉 All tests passed! System is ready for production.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print("\n💡 Next Steps:")
    print("   • Deploy to cloud (AWS, GCP, Azure)")
    print("   • Integrate with your website/app")
    print("   • Set up monitoring and analytics")
    print("   • Implement A/B testing")

if __name__ == "__main__":
    main()