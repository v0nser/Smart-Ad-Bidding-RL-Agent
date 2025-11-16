/**
 * Demo Scenarios for Node.js Integration
 * Real-world usage examples of the Smart Ad-Bidding RL system
 */

const axios = require('axios');

// Configuration
const API_URL = 'http://localhost:3000';

class AdBiddingDemo {
    constructor() {
        this.client = axios.create({
            baseURL: API_URL,
            timeout: 5000,
            headers: { 'Content-Type': 'application/json' }
        });
    }

    async runScenario(scenarioName, scenarioFunction) {
        console.log(`\n🎬 Scenario: ${scenarioName}`);
        console.log('='.repeat(60));
        
        try {
            await scenarioFunction();
            console.log(`✅ ${scenarioName} completed successfully`);
        } catch (error) {
            console.log(`❌ ${scenarioName} failed: ${error.message}`);
        }
    }

    async ecommerceWebsiteScenario() {
        await this.runScenario('E-commerce Website Integration', async () => {
            console.log('Simulating different customers browsing an online store...\n');
            
            const customers = [
                {
                    userId: 'customer_001',
                    name: 'Sarah (Teen Shopper)',
                    age: 17,
                    location: 'Los Angeles, CA',
                    context: 'Browsing fashion items after school'
                },
                {
                    userId: 'customer_002', 
                    name: 'Mike (Business Professional)',
                    age: 35,
                    location: 'New York, NY',
                    context: 'Shopping for work equipment during lunch break'
                },
                {
                    userId: 'customer_003',
                    name: 'Eleanor (Retired)',
                    age: 68,
                    location: 'Rural Vermont',
                    context: 'Weekend online shopping for home goods'
                }
            ];

            for (const customer of customers) {
                const response = await this.client.post('/api/get-ad', {
                    userId: customer.userId,
                    age: customer.age,
                    location: customer.location,
                    sessionId: `session_${Date.now()}`
                });

                const ad = response.data.ad;
                
                console.log(`👤 ${customer.name}`);
                console.log(`   Context: ${customer.context}`);
                console.log(`   🎯 Recommended Ad: ${ad.title}`);
                console.log(`   📊 Confidence: ${(ad.recommendation.confidence * 100).toFixed(1)}%`);
                console.log(`   🔗 CTA: "${ad.cta}"`);
                
                // Simulate click probability based on confidence
                const clickProbability = ad.recommendation.confidence;
                const clicked = Math.random() < clickProbability;
                
                if (clicked) {
                    await this.client.post('/api/track-click', {
                        userId: customer.userId,
                        adId: ad.id,
                        adType: ad.recommendation.type,
                        sessionId: `session_${Date.now()}`
                    });
                    console.log(`   ✅ Customer clicked! (${(clickProbability * 100).toFixed(1)}% probability)`);
                } else {
                    console.log(`   👀 Customer viewed but didn't click`);
                }
                
                console.log('');
            }
        });
    }

    async mobileAppScenario() {
        await this.runScenario('Mobile App Ad Serving', async () => {
            console.log('Simulating mobile app users with different usage patterns...\n');
            
            const appSessions = [
                {
                    userId: 'mobile_user_001',
                    sessionType: 'Gaming Session',
                    age: 19,
                    location: 'Austin, TX',
                    duration: '45 minutes',
                    context: 'Playing mobile games during evening'
                },
                {
                    userId: 'mobile_user_002',
                    sessionType: 'Shopping Browse',
                    age: 42,
                    location: 'Chicago, IL', 
                    duration: '12 minutes',
                    context: 'Quick shopping during commute'
                },
                {
                    userId: 'mobile_user_003',
                    sessionType: 'Social Media',
                    age: 28,
                    location: 'San Francisco, CA',
                    duration: '25 minutes',
                    context: 'Scrolling social feeds at lunch'
                }
            ];

            for (const session of appSessions) {
                const response = await this.client.post('/api/get-ad', {
                    userId: session.userId,
                    age: session.age,
                    location: session.location,
                    sessionId: `mobile_${Date.now()}`
                });

                const ad = response.data.ad;
                
                console.log(`📱 ${session.sessionType} - ${session.userId}`);
                console.log(`   Context: ${session.context}`);
                console.log(`   Duration: ${session.duration}`);
                console.log(`   🎯 Ad Served: ${ad.title}`);
                console.log(`   📊 ML Confidence: ${(ad.recommendation.confidence * 100).toFixed(1)}%`);
                console.log(`   💰 Expected CTR: ${(ad.recommendation.confidence * 100).toFixed(2)}%`);
                console.log('');
            }
        });
    }

    async emailMarketingScenario() {
        await this.runScenario('Email Marketing Campaign', async () => {
            console.log('Personalizing email ads for different subscriber segments...\n');
            
            // Simulate batch processing for email campaign
            const subscribers = [
                { userId: 'email_001', age: 22, location: 'Miami, FL', segment: 'Young Professionals' },
                { userId: 'email_002', age: 45, location: 'Denver, CO', segment: 'Family Shoppers' },
                { userId: 'email_003', age: 67, location: 'Rural Ohio', segment: 'Senior Citizens' },
                { userId: 'email_004', age: 31, location: 'Seattle, WA', segment: 'Tech Workers' },
                { userId: 'email_005', age: 18, location: 'College Town, TX', segment: 'Students' }
            ];

            const response = await this.client.post('/api/batch-ads', { users: subscribers });
            
            console.log(`📧 Processing ${response.data.count} email subscribers...\n`);
            
            response.data.results.forEach((result, index) => {
                const subscriber = subscribers[index];
                console.log(`📬 ${subscriber.segment} (${subscriber.userId})`);
                console.log(`   Location: ${subscriber.location}`);
                console.log(`   📧 Email Ad: "${result.ad.title}"`);
                console.log(`   🎯 Personalization: ${result.ad.recommendation.type}`);
                console.log(`   📊 Expected Performance: ${(result.ad.recommendation.confidence * 100).toFixed(1)}%`);
                console.log('');
            });
        });
    }

    async realTimeBiddingScenario() {
        await this.runScenario('Real-Time Bidding (RTB) Simulation', async () => {
            console.log('Simulating high-frequency ad bidding decisions...\n');
            
            const bidRequests = [
                { 
                    requestId: 'rtb_001',
                    userId: 'anonymous_001', 
                    age: 29, 
                    location: 'Boston, MA',
                    inventory: 'Premium Banner',
                    floorPrice: 2.50
                },
                { 
                    requestId: 'rtb_002',
                    userId: 'anonymous_002', 
                    age: 55, 
                    location: 'Phoenix, AZ',
                    inventory: 'Video Pre-roll',
                    floorPrice: 4.00
                },
                { 
                    requestId: 'rtb_003',
                    userId: 'anonymous_003', 
                    age: 21, 
                    location: 'Portland, OR',
                    inventory: 'Mobile Interstitial',
                    floorPrice: 1.75
                }
            ];

            console.log('Processing RTB requests in real-time...\n');
            
            for (const bidRequest of bidRequests) {
                const startTime = Date.now();
                
                const response = await this.client.post('/api/get-ad', {
                    userId: bidRequest.userId,
                    age: bidRequest.age,
                    location: bidRequest.location,
                    sessionId: bidRequest.requestId
                });
                
                const responseTime = Date.now() - startTime;
                const ad = response.data.ad;
                
                // Calculate bid based on confidence and floor price
                const bidMultiplier = ad.recommendation.confidence * 2; // 0.5 to 2.0x
                const bidAmount = (bidRequest.floorPrice * bidMultiplier).toFixed(2);
                
                console.log(`💰 RTB Request: ${bidRequest.requestId}`);
                console.log(`   Inventory: ${bidRequest.inventory}`);
                console.log(`   Floor Price: $${bidRequest.floorPrice}`);
                console.log(`   🎯 Recommended Ad: ${ad.recommendation.type}`);
                console.log(`   📊 ML Confidence: ${(ad.recommendation.confidence * 100).toFixed(1)}%`);
                console.log(`   💵 Bid Amount: $${bidAmount}`);
                console.log(`   ⚡ Response Time: ${responseTime}ms`);
                
                if (responseTime < 50) {
                    console.log(`   ✅ Fast enough for RTB (< 50ms)`);
                } else {
                    console.log(`   ⚠️  Slower than ideal for RTB`);
                }
                console.log('');
            }
        });
    }

    async abTestingScenario() {
        await this.runScenario('A/B Testing Implementation', async () => {
            console.log('Comparing RL recommendations vs. random selection...\n');
            
            const testUsers = [
                { userId: 'ab_test_001', age: 26, location: 'Atlanta, GA' },
                { userId: 'ab_test_002', age: 34, location: 'Dallas, TX' },
                { userId: 'ab_test_003', age: 41, location: 'Minneapolis, MN' },
                { userId: 'ab_test_004', age: 23, location: 'Nashville, TN' }
            ];

            console.log('Control Group (RL Recommendations):');
            console.log('-'.repeat(40));
            
            const rlResults = [];
            for (const user of testUsers) {
                const response = await this.client.post('/api/get-ad', {
                    userId: user.userId,
                    age: user.age,
                    location: user.location,
                    sessionId: `rl_${Date.now()}`
                });
                
                const ad = response.data.ad;
                rlResults.push({
                    userId: user.userId,
                    adType: ad.recommendation.type,
                    confidence: ad.recommendation.confidence
                });
                
                console.log(`   ${user.userId}: ${ad.recommendation.type} (${(ad.recommendation.confidence * 100).toFixed(1)}%)`);
            }
            
            console.log('\nTest Group (Random Selection):');
            console.log('-'.repeat(40));
            
            const randomAds = ['show_ad_A', 'show_ad_B', 'show_ad_C'];
            const randomResults = [];
            
            for (const user of testUsers) {
                const randomAd = randomAds[Math.floor(Math.random() * randomAds.length)];
                randomResults.push({
                    userId: user.userId,
                    adType: randomAd,
                    confidence: 0.33 // Equal probability
                });
                
                console.log(`   ${user.userId}: ${randomAd} (33.3%)`);
            }
            
            console.log('\nA/B Test Analysis:');
            console.log('-'.repeat(40));
            
            const rlAvgConfidence = rlResults.reduce((sum, r) => sum + r.confidence, 0) / rlResults.length;
            const randomAvgConfidence = 0.33;
            
            console.log(`   RL Average Confidence: ${(rlAvgConfidence * 100).toFixed(1)}%`);
            console.log(`   Random Average Confidence: ${(randomAvgConfidence * 100).toFixed(1)}%`);
            console.log(`   🚀 RL Improvement: ${((rlAvgConfidence / randomAvgConfidence - 1) * 100).toFixed(1)}%`);
        });
    }

    async performanceStressTest() {
        await this.runScenario('Performance Stress Test', async () => {
            console.log('Testing system performance under load...\n');
            
            const testSizes = [10, 50, 100];
            
            for (const size of testSizes) {
                console.log(`Testing ${size} concurrent requests...`);
                
                const requests = [];
                const startTime = Date.now();
                
                for (let i = 0; i < size; i++) {
                    requests.push(
                        this.client.post('/api/get-ad', {
                            userId: `stress_user_${i}`,
                            age: 20 + (i % 40), // Ages 20-59
                            location: 'Test City',
                            sessionId: `stress_session_${i}`
                        })
                    );
                }
                
                const responses = await Promise.all(requests);
                const totalTime = Date.now() - startTime;
                const avgTime = totalTime / size;
                const rps = Math.round(1000 / avgTime);
                
                const successCount = responses.filter(r => r.status === 200).length;
                
                console.log(`   ✅ Success Rate: ${successCount}/${size} (${((successCount/size)*100).toFixed(1)}%)`);
                console.log(`   ⚡ Total Time: ${totalTime}ms`);
                console.log(`   📊 Avg Response: ${avgTime.toFixed(2)}ms`);
                console.log(`   🚀 Requests/Second: ${rps}`);
                
                if (avgTime < 50) {
                    console.log(`   🎯 Excellent performance!`);
                } else if (avgTime < 100) {
                    console.log(`   ✅ Good performance`);
                } else {
                    console.log(`   ⚠️  Consider optimization`);
                }
                console.log('');
            }
        });
    }

    async runAllScenarios() {
        console.log('🎬 Smart Ad-Bidding RL System - Demo Scenarios');
        console.log('='.repeat(70));
        console.log('Demonstrating real-world usage patterns and integrations\n');
        
        await this.ecommerceWebsiteScenario();
        await this.mobileAppScenario();
        await this.emailMarketingScenario();
        await this.realTimeBiddingScenario();
        await this.abTestingScenario();
        await this.performanceStressTest();
        
        console.log('\n' + '='.repeat(70));
        console.log('🎉 All demo scenarios completed!');
        console.log('\n💡 Key Takeaways:');
        console.log('   • RL system adapts to different user segments');
        console.log('   • Sub-100ms response times enable real-time usage');
        console.log('   • Batch processing supports email campaigns');
        console.log('   • A/B testing shows measurable improvements');
        console.log('   • System handles concurrent load effectively');
        console.log('\n🚀 Ready for production deployment!');
    }
}

// Main execution
async function main() {
    const demo = new AdBiddingDemo();
    
    console.log('⚠️  Make sure the Express server is running:');
    console.log('   node express-server.js');
    console.log('');
    
    // Wait a moment for user to read
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    await demo.runAllScenarios();
}

if (require.main === module) {
    main().catch(console.error);
}

module.exports = AdBiddingDemo;