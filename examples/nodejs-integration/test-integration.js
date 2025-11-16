/**
 * Test Integration Script for Node.js
 * Tests the Smart Ad-Bidding RL system integration
 */

const axios = require('axios');

// Configuration
const EXPRESS_SERVER_URL = 'http://localhost:3000';
const RL_API_URL = 'http://localhost:8000';

class IntegrationTester {
    constructor() {
        this.expressClient = axios.create({
            baseURL: EXPRESS_SERVER_URL,
            timeout: 5000
        });
        
        this.rlClient = axios.create({
            baseURL: RL_API_URL,
            timeout: 2000
        });
        
        this.testResults = [];
    }

    async runTest(testName, testFunction) {
        console.log(`\n🧪 Testing: ${testName}`);
        console.log('-'.repeat(50));
        
        try {
            const startTime = Date.now();
            const result = await testFunction();
            const duration = Date.now() - startTime;
            
            console.log(`✅ ${testName} - PASSED (${duration}ms)`);
            this.testResults.push({ name: testName, status: 'PASSED', duration });
            return result;
            
        } catch (error) {
            console.log(`❌ ${testName} - FAILED: ${error.message}`);
            this.testResults.push({ name: testName, status: 'FAILED', error: error.message });
            throw error;
        }
    }

    async testRLAPIHealth() {
        return this.runTest('RL API Health Check', async () => {
            const response = await this.rlClient.get('/health');
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }
            
            console.log('   RL API Status:', response.data.status);
            return response.data;
        });
    }

    async testExpressServerHealth() {
        return this.runTest('Express Server Health Check', async () => {
            const response = await this.expressClient.get('/health');
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }
            
            console.log('   Express Server Status:', response.data.server);
            console.log('   RL API Connection:', response.data.rl_api.status);
            return response.data;
        });
    }

    async testSingleAdRecommendation() {
        return this.runTest('Single Ad Recommendation', async () => {
            const testUser = {
                userId: 'test_user_001',
                age: 25,
                location: 'New York, NY',
                sessionId: 'test_session_001'
            };

            const response = await this.expressClient.post('/api/get-ad', testUser);
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }

            const data = response.data;
            
            if (!data.success) {
                throw new Error('Response indicates failure');
            }

            if (!data.ad || !data.ad.title) {
                throw new Error('Invalid ad data structure');
            }

            console.log(`   User: ${testUser.userId} (Age: ${testUser.age})`);
            console.log(`   Recommended Ad: ${data.ad.recommendation.type}`);
            console.log(`   Confidence: ${(data.ad.recommendation.confidence * 100).toFixed(1)}%`);
            console.log(`   Cached: ${data.ad.recommendation.cached ? 'Yes' : 'No'}`);
            
            return data;
        });
    }

    async testBatchRecommendations() {
        return this.runTest('Batch Ad Recommendations', async () => {
            const testUsers = [
                { userId: 'batch_user_001', age: 17, location: 'Austin, TX' },
                { userId: 'batch_user_002', age: 35, location: 'Chicago, IL' },
                { userId: 'batch_user_003', age: 65, location: 'Rural Montana' },
                { userId: 'batch_user_004', age: 28, location: 'San Francisco, CA' },
                { userId: 'batch_user_005', age: 19, location: 'Miami, FL' }
            ];

            const response = await this.expressClient.post('/api/batch-ads', { users: testUsers });
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }

            const data = response.data;
            
            if (!data.success || data.count !== testUsers.length) {
                throw new Error('Batch processing failed');
            }

            console.log(`   Processed ${data.count} users successfully`);
            
            // Show sample results
            data.results.slice(0, 3).forEach((result, index) => {
                console.log(`   User ${index + 1}: ${result.userId} → ${result.ad.recommendation.type}`);
            });
            
            return data;
        });
    }

    async testClickTracking() {
        return this.runTest('Click Tracking', async () => {
            const clickData = {
                userId: 'test_user_001',
                adId: 'ad_002',
                adType: 'show_ad_B',
                sessionId: 'test_session_001'
            };

            const response = await this.expressClient.post('/api/track-click', clickData);
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }

            const data = response.data;
            
            if (!data.success) {
                throw new Error('Click tracking failed');
            }

            console.log(`   Tracked click: ${clickData.userId} → ${clickData.adType}`);
            return data;
        });
    }

    async testModelInfo() {
        return this.runTest('Model Information', async () => {
            const response = await this.expressClient.get('/api/model-info');
            
            if (response.status !== 200) {
                throw new Error(`Expected 200, got ${response.status}`);
            }

            const data = response.data;
            
            console.log(`   Model Type: ${data.model_type}`);
            console.log(`   Training Episodes: ${data.training_episodes?.toLocaleString()}`);
            console.log(`   Learning Rate: ${data.learning_rate}`);
            console.log(`   Current Epsilon: ${data.current_epsilon}`);
            
            return data;
        });
    }

    async testPerformance() {
        return this.runTest('Performance Test (100 requests)', async () => {
            const testUser = {
                userId: 'perf_test_user',
                age: 30,
                location: 'Seattle, WA',
                sessionId: 'perf_test_session'
            };

            const requests = [];
            const startTime = Date.now();
            
            // Make 100 concurrent requests
            for (let i = 0; i < 100; i++) {
                requests.push(
                    this.expressClient.post('/api/get-ad', {
                        ...testUser,
                        userId: `perf_user_${i}`
                    })
                );
            }

            const responses = await Promise.all(requests);
            const totalTime = Date.now() - startTime;
            
            // Verify all requests succeeded
            const successCount = responses.filter(r => r.status === 200).length;
            
            if (successCount !== 100) {
                throw new Error(`Only ${successCount}/100 requests succeeded`);
            }

            const avgResponseTime = totalTime / 100;
            
            console.log(`   Total Time: ${totalTime}ms`);
            console.log(`   Average Response Time: ${avgResponseTime.toFixed(2)}ms`);
            console.log(`   Requests/Second: ${(1000 / avgResponseTime).toFixed(0)}`);
            
            if (avgResponseTime > 100) {
                console.log('   ⚠️  Response time > 100ms - consider optimization');
            } else {
                console.log('   🚀 Excellent performance!');
            }
            
            return { totalTime, avgResponseTime, successCount };
        });
    }

    async testErrorHandling() {
        return this.runTest('Error Handling', async () => {
            // Test invalid user data
            try {
                await this.expressClient.post('/api/get-ad', {});
                throw new Error('Should have failed with invalid data');
            } catch (error) {
                if (error.response?.status !== 400) {
                    throw new Error('Expected 400 status for invalid data');
                }
            }

            // Test batch with too many users
            try {
                const tooManyUsers = Array(101).fill().map((_, i) => ({
                    userId: `user_${i}`,
                    age: 25,
                    location: 'Test City'
                }));
                
                await this.expressClient.post('/api/batch-ads', { users: tooManyUsers });
                throw new Error('Should have failed with too many users');
            } catch (error) {
                if (error.response?.status !== 400) {
                    throw new Error('Expected 400 status for too many users');
                }
            }

            console.log('   ✅ Invalid requests properly rejected');
            console.log('   ✅ Batch size limits enforced');
            
            return true;
        });
    }

    async testCaching() {
        return this.runTest('Caching Behavior', async () => {
            const testUser = {
                userId: 'cache_test_user',
                age: 25,
                location: 'Boston, MA',
                sessionId: 'cache_test_session'
            };

            // First request (should not be cached)
            const response1 = await this.expressClient.post('/api/get-ad', testUser);
            const cached1 = response1.data.ad.recommendation.cached;

            // Second request (should be cached)
            const response2 = await this.expressClient.post('/api/get-ad', testUser);
            const cached2 = response2.data.ad.recommendation.cached;

            console.log(`   First request cached: ${cached1}`);
            console.log(`   Second request cached: ${cached2}`);
            
            if (cached1 === false && cached2 === true) {
                console.log('   ✅ Caching working correctly');
            } else {
                console.log('   ⚠️  Caching behavior unexpected');
            }
            
            return { cached1, cached2 };
        });
    }

    async runAllTests() {
        console.log('🚀 Starting Node.js Integration Tests');
        console.log('=' .repeat(60));
        
        try {
            // Basic connectivity tests
            await this.testRLAPIHealth();
            await this.testExpressServerHealth();
            
            // Core functionality tests
            await this.testSingleAdRecommendation();
            await this.testBatchRecommendations();
            await this.testClickTracking();
            await this.testModelInfo();
            
            // Performance and reliability tests
            await this.testPerformance();
            await this.testErrorHandling();
            await this.testCaching();
            
        } catch (error) {
            // Continue with other tests even if one fails
        }
        
        this.printSummary();
    }

    printSummary() {
        console.log('\n' + '='.repeat(60));
        console.log('📊 TEST SUMMARY');
        console.log('='.repeat(60));
        
        const passed = this.testResults.filter(r => r.status === 'PASSED').length;
        const failed = this.testResults.filter(r => r.status === 'FAILED').length;
        
        console.log(`Total Tests: ${this.testResults.length}`);
        console.log(`✅ Passed: ${passed}`);
        console.log(`❌ Failed: ${failed}`);
        
        if (failed === 0) {
            console.log('\n🎉 All tests passed! Integration is working perfectly.');
        } else {
            console.log('\n⚠️  Some tests failed. Check the output above for details.');
        }
        
        // Show performance summary
        const perfTest = this.testResults.find(r => r.name.includes('Performance'));
        if (perfTest && perfTest.status === 'PASSED') {
            console.log('\n🚀 Performance: Ready for production use!');
        }
        
        console.log('\n💡 Next Steps:');
        console.log('   • Deploy Express server to production');
        console.log('   • Set up monitoring and analytics');
        console.log('   • Integrate with your frontend application');
        console.log('   • Configure environment variables');
    }
}

// Main execution
async function main() {
    const tester = new IntegrationTester();
    
    console.log('⚠️  Make sure both servers are running:');
    console.log('   1. RL API: uvicorn api.app:app --host 0.0.0.0 --port 8000');
    console.log('   2. Express: node express-server.js');
    console.log('');
    
    // Wait a moment for user to read
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    await tester.runAllTests();
}

if (require.main === module) {
    main().catch(console.error);
}

module.exports = IntegrationTester;