/**
 * Simple Node.js Integration Example
 * Minimal example showing how to integrate with the Smart Ad-Bidding RL system
 */

const axios = require('axios');

// Configuration
const RL_API_URL = 'http://localhost:8000';

/**
 * Simple Ad Service Class
 */
class SimpleAdService {
    constructor(apiUrl = RL_API_URL) {
        this.apiUrl = apiUrl;
        this.client = axios.create({
            baseURL: apiUrl,
            timeout: 1000, // 1 second timeout
            headers: { 'Content-Type': 'application/json' }
        });
    }

    /**
     * Get current time period
     */
    getTimePeriod() {
        const hour = new Date().getHours();
        if (hour >= 6 && hour < 12) return 'morning';
        if (hour >= 12 && hour < 18) return 'afternoon';
        return 'night';
    }

    /**
     * Map age to RL model groups
     */
    mapAge(age) {
        if (!age || age < 20) return 'teen';
        if (age < 60) return 'adult';
        return 'senior';
    }

    /**
     * Map location to RL model types
     */
    mapLocation(location) {
        if (!location) return 'urban';
        const loc = location.toLowerCase();
        if (loc.includes('rural') || loc.includes('country')) return 'rural';
        if (loc.includes('suburb')) return 'suburban';
        return 'urban';
    }

    /**
     * Get ad recommendation for a user
     */
    async getAdRecommendation(user) {
        try {
            const userProfile = {
                user_age_group: this.mapAge(user.age),
                user_location: this.mapLocation(user.location),
                time_of_day: this.getTimePeriod()
            };

            console.log(`🔍 Getting recommendation for:`, userProfile);

            const response = await this.client.post('/get-recommendation', userProfile);
            
            return {
                success: true,
                recommendation: response.data.recommended_ad,
                confidence: response.data.confidence,
                userProfile
            };

        } catch (error) {
            console.error('❌ API Error:', error.message);
            
            // Return fallback
            return {
                success: false,
                recommendation: 'show_ad_B', // Default fallback
                confidence: 0.5,
                error: error.message
            };
        }
    }
}

/**
 * Example usage functions
 */

async function basicExample() {
    console.log('🚀 Basic Ad Recommendation Example');
    console.log('='.repeat(50));

    const adService = new SimpleAdService();

    // Example user
    const user = {
        id: 'user_123',
        age: 28,
        location: 'San Francisco, CA'
    };

    console.log(`👤 User: ${user.id} (Age: ${user.age}, Location: ${user.location})`);

    const result = await adService.getAdRecommendation(user);

    if (result.success) {
        console.log(`✅ Recommendation: ${result.recommendation}`);
        console.log(`📊 Confidence: ${(result.confidence * 100).toFixed(1)}%`);
    } else {
        console.log(`⚠️  Using fallback: ${result.recommendation}`);
        console.log(`❌ Error: ${result.error}`);
    }

    return result;
}

async function multipleUsersExample() {
    console.log('\n👥 Multiple Users Example');
    console.log('='.repeat(50));

    const adService = new SimpleAdService();

    const users = [
        { id: 'teen_user', age: 17, location: 'Austin, TX' },
        { id: 'adult_user', age: 35, location: 'New York, NY' },
        { id: 'senior_user', age: 68, location: 'Rural Montana' }
    ];

    for (const user of users) {
        console.log(`\n👤 ${user.id}:`);
        const result = await adService.getAdRecommendation(user);
        
        if (result.success) {
            console.log(`   🎯 ${result.recommendation} (${(result.confidence * 100).toFixed(1)}%)`);
        } else {
            console.log(`   ⚠️  Fallback: ${result.recommendation}`);
        }
    }
}

async function ecommerceIntegrationExample() {
    console.log('\n🛒 E-commerce Integration Example');
    console.log('='.repeat(50));

    const adService = new SimpleAdService();

    // Simulate e-commerce scenarios
    const scenarios = [
        {
            name: 'Product Page Visit',
            user: { age: 25, location: 'Chicago, IL' },
            context: 'User viewing electronics'
        },
        {
            name: 'Checkout Process',
            user: { age: 42, location: 'Seattle, WA' },
            context: 'User in shopping cart'
        },
        {
            name: 'Homepage Browse',
            user: { age: 19, location: 'Miami, FL' },
            context: 'First-time visitor'
        }
    ];

    for (const scenario of scenarios) {
        console.log(`\n📄 ${scenario.name}:`);
        console.log(`   Context: ${scenario.context}`);
        
        const result = await adService.getAdRecommendation(scenario.user);
        
        if (result.success) {
            console.log(`   🎯 Show: ${result.recommendation}`);
            console.log(`   📊 Expected CTR: ${(result.confidence * 100).toFixed(1)}%`);
            
            // Simulate ad content mapping
            const adContent = {
                'show_ad_A': 'Premium Product Sale - 30% Off',
                'show_ad_B': 'Limited Time Flash Sale - 50% Off',
                'show_ad_C': 'New Arrivals - Latest Collection'
            };
            
            console.log(`   📢 Ad Content: "${adContent[result.recommendation]}"`);
        } else {
            console.log(`   ⚠️  Fallback ad displayed`);
        }
    }
}

async function performanceTest() {
    console.log('\n⚡ Performance Test');
    console.log('='.repeat(50));

    const adService = new SimpleAdService();
    const testUser = { age: 30, location: 'Boston, MA' };
    
    console.log('Testing 10 concurrent requests...');
    
    const requests = [];
    const startTime = Date.now();
    
    for (let i = 0; i < 10; i++) {
        requests.push(adService.getAdRecommendation(testUser));
    }
    
    const results = await Promise.all(requests);
    const totalTime = Date.now() - startTime;
    
    const successCount = results.filter(r => r.success).length;
    const avgTime = totalTime / 10;
    
    console.log(`✅ Success Rate: ${successCount}/10 (${(successCount/10*100).toFixed(0)}%)`);
    console.log(`⚡ Total Time: ${totalTime}ms`);
    console.log(`📊 Average Response: ${avgTime.toFixed(1)}ms`);
    
    if (avgTime < 50) {
        console.log('🚀 Excellent performance for real-time usage!');
    } else if (avgTime < 200) {
        console.log('✅ Good performance for most applications');
    } else {
        console.log('⚠️  Consider optimization for high-traffic scenarios');
    }
}

/**
 * Main execution
 */
async function main() {
    console.log('🎯 Smart Ad-Bidding RL System - Node.js Integration');
    console.log('='.repeat(60));
    console.log('Simple examples for Node.js developers\n');

    try {
        // Run examples
        await basicExample();
        await multipleUsersExample();
        await ecommerceIntegrationExample();
        await performanceTest();

        console.log('\n' + '='.repeat(60));
        console.log('🎉 All examples completed successfully!');
        console.log('\n💡 Integration Tips:');
        console.log('   • Always handle API failures with fallback ads');
        console.log('   • Cache recommendations for similar users');
        console.log('   • Use timeouts (< 100ms) for real-time scenarios');
        console.log('   • Log recommendations for analytics and A/B testing');
        console.log('\n🚀 Ready to integrate into your Node.js application!');

    } catch (error) {
        console.error('\n❌ Example failed:', error.message);
        console.log('\n⚠️  Make sure the RL API server is running:');
        console.log('   uvicorn api.app:app --host 0.0.0.0 --port 8000');
    }
}

// Export for use in other modules
module.exports = { SimpleAdService };

// Run if called directly
if (require.main === module) {
    main();
}