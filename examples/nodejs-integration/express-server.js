/**
 * Express.js Server Integration Example
 * Smart Ad-Bidding RL System for Node.js developers
 */

const express = require('express');
const axios = require('axios');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(express.json());
app.use(cors());

// Configuration
const RL_API_URL = process.env.RL_API_URL || 'http://localhost:8000';
const API_TIMEOUT = 100; // 100ms timeout for real-time performance

/**
 * Ad Recommendation Service Class
 */
class AdRecommendationService {
    constructor(apiUrl = RL_API_URL) {
        this.apiUrl = apiUrl;
        this.axiosInstance = axios.create({
            baseURL: apiUrl,
            timeout: API_TIMEOUT,
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        // Cache for frequent requests (5 minute TTL)
        this.cache = new Map();
        this.cacheTimeout = 5 * 60 * 1000; // 5 minutes
    }

    /**
     * Get current time period for the RL model
     */
    getCurrentTimePeriod() {
        const hour = new Date().getHours();
        
        if (hour >= 6 && hour < 12) return 'morning';
        if (hour >= 12 && hour < 18) return 'afternoon';
        return 'night';
    }

    /**
     * Map user age to RL model age groups
     */
    mapAgeToGroup(age) {
        if (!age) return 'adult'; // Default
        if (age < 20) return 'teen';
        if (age < 60) return 'adult';
        return 'senior';
    }

    /**
     * Map user location to RL model location types
     */
    mapLocationToType(location) {
        if (!location) return 'urban'; // Default
        
        const locationLower = location.toLowerCase();
        const urbanAreas = ['new york', 'los angeles', 'chicago', 'houston', 'city'];
        const ruralKeywords = ['rural', 'farm', 'country', 'village'];
        
        if (urbanAreas.some(city => locationLower.includes(city))) {
            return 'urban';
        }
        if (ruralKeywords.some(keyword => locationLower.includes(keyword))) {
            return 'rural';
        }
        return 'suburban';
    }

    /**
     * Generate cache key for user profile
     */
    getCacheKey(userProfile) {
        return `${userProfile.user_age_group}_${userProfile.user_location}_${userProfile.time_of_day}`;
    }

    /**
     * Get ad recommendation with caching
     */
    async getRecommendation(userProfile) {
        const cacheKey = this.getCacheKey(userProfile);
        
        // Check cache first
        const cached = this.cache.get(cacheKey);
        if (cached && Date.now() - cached.timestamp < this.cacheTimeout) {
            return { ...cached.data, cached: true };
        }

        try {
            const response = await this.axiosInstance.post('/get-recommendation', userProfile);
            const recommendation = response.data;
            
            // Cache the result
            this.cache.set(cacheKey, {
                data: recommendation,
                timestamp: Date.now()
            });
            
            return { ...recommendation, cached: false };
            
        } catch (error) {
            console.error('RL API Error:', error.message);
            
            // Return fallback ad
            return {
                recommended_ad: 'show_ad_B', // Best performing fallback
                action_id: 1,
                confidence: 0.5,
                fallback: true,
                error: error.message
            };
        }
    }

    /**
     * Get batch recommendations
     */
    async getBatchRecommendations(userProfiles) {
        try {
            const response = await this.axiosInstance.post('/batch-recommendations', userProfiles);
            return response.data.recommendations;
        } catch (error) {
            console.error('Batch API Error:', error.message);
            // Return fallback for all users
            return userProfiles.map(() => ({
                recommended_ad: 'show_ad_B',
                action_id: 1,
                confidence: 0.5,
                fallback: true
            }));
        }
    }

    /**
     * Health check for the RL API
     */
    async healthCheck() {
        try {
            const response = await this.axiosInstance.get('/health');
            return response.data;
        } catch (error) {
            return { status: 'unhealthy', error: error.message };
        }
    }
}

// Initialize the service
const adService = new AdRecommendationService();

/**
 * Ad Content Mapping
 */
const adContent = {
    'show_ad_A': {
        id: 'ad_001',
        title: 'Premium Product Sale',
        description: 'Get 30% off premium products',
        imageUrl: '/static/ads/premium_sale.jpg',
        clickUrl: '/products/premium',
        cta: 'Shop Now'
    },
    'show_ad_B': {
        id: 'ad_002',
        title: 'Limited Time Offer',
        description: 'Flash sale - 50% off selected items',
        imageUrl: '/static/ads/limited_offer.jpg',
        clickUrl: '/deals/flash-sale',
        cta: 'Get Deal'
    },
    'show_ad_C': {
        id: 'ad_003',
        title: 'New Arrivals',
        description: 'Check out our latest collection',
        imageUrl: '/static/ads/new_arrivals.jpg',
        clickUrl: '/products/new',
        cta: 'Explore'
    }
};

/**
 * Routes
 */

// Health check endpoint
app.get('/health', async (req, res) => {
    const rlHealth = await adService.healthCheck();
    res.json({
        server: 'healthy',
        rl_api: rlHealth,
        timestamp: new Date().toISOString()
    });
});

// Get personalized ad for a user
app.post('/api/get-ad', async (req, res) => {
    try {
        const { userId, age, location, sessionId } = req.body;
        
        // Validate required fields
        if (!userId) {
            return res.status(400).json({ error: 'userId is required' });
        }

        // Convert user data to RL model format
        const userProfile = {
            user_age_group: adService.mapAgeToGroup(age),
            user_location: adService.mapLocationToType(location),
            time_of_day: adService.getCurrentTimePeriod()
        };

        // Get recommendation from RL model
        const recommendation = await adService.getRecommendation(userProfile);
        
        // Get ad content
        const adData = adContent[recommendation.recommended_ad];
        
        // Log for analytics
        console.log(`📊 Ad served: ${userId} -> ${recommendation.recommended_ad} (confidence: ${recommendation.confidence?.toFixed(3)})`);
        
        res.json({
            success: true,
            userId,
            sessionId,
            ad: {
                ...adData,
                recommendation: {
                    type: recommendation.recommended_ad,
                    confidence: recommendation.confidence,
                    cached: recommendation.cached,
                    fallback: recommendation.fallback
                }
            },
            userProfile,
            timestamp: new Date().toISOString()
        });

    } catch (error) {
        console.error('Error serving ad:', error);
        res.status(500).json({ 
            error: 'Failed to get ad recommendation',
            details: error.message 
        });
    }
});

// Batch ad recommendations for multiple users
app.post('/api/batch-ads', async (req, res) => {
    try {
        const { users } = req.body;
        
        if (!Array.isArray(users) || users.length === 0) {
            return res.status(400).json({ error: 'users array is required' });
        }

        if (users.length > 100) {
            return res.status(400).json({ error: 'Maximum 100 users per batch' });
        }

        // Convert all users to RL model format
        const userProfiles = users.map(user => ({
            user_age_group: adService.mapAgeToGroup(user.age),
            user_location: adService.mapLocationToType(user.location),
            time_of_day: adService.getCurrentTimePeriod()
        }));

        // Get batch recommendations
        const recommendations = await adService.getBatchRecommendations(userProfiles);
        
        // Combine with ad content
        const results = users.map((user, index) => {
            const recommendation = recommendations[index];
            const adData = adContent[recommendation.recommended_ad];
            
            return {
                userId: user.userId,
                ad: {
                    ...adData,
                    recommendation: {
                        type: recommendation.recommended_ad,
                        confidence: recommendation.confidence,
                        fallback: recommendation.fallback
                    }
                }
            };
        });

        res.json({
            success: true,
            count: results.length,
            results,
            timestamp: new Date().toISOString()
        });

    } catch (error) {
        console.error('Error in batch ads:', error);
        res.status(500).json({ 
            error: 'Failed to get batch recommendations',
            details: error.message 
        });
    }
});

// Analytics endpoint - track ad clicks
app.post('/api/track-click', async (req, res) => {
    try {
        const { userId, adId, adType, sessionId } = req.body;
        
        // Log click for analytics (in production, send to analytics service)
        console.log(`🎯 Ad clicked: ${userId} -> ${adType} (${adId}) session: ${sessionId}`);
        
        // Here you would typically:
        // 1. Store in analytics database
        // 2. Send to tracking service (Google Analytics, etc.)
        // 3. Update RL model training data
        
        res.json({
            success: true,
            message: 'Click tracked successfully',
            timestamp: new Date().toISOString()
        });

    } catch (error) {
        console.error('Error tracking click:', error);
        res.status(500).json({ 
            error: 'Failed to track click',
            details: error.message 
        });
    }
});

// Get RL model information
app.get('/api/model-info', async (req, res) => {
    try {
        const response = await adService.axiosInstance.get('/model-info');
        res.json(response.data);
    } catch (error) {
        res.status(503).json({ 
            error: 'RL model not available',
            details: error.message 
        });
    }
});

// Example frontend integration endpoint
app.get('/demo', (req, res) => {
    res.send(`
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Ad-Bidding Demo</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .ad-container { border: 2px solid #ddd; padding: 20px; margin: 20px 0; border-radius: 8px; }
            .user-form { background: #f5f5f5; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
            button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
            button:hover { background: #0056b3; }
            .ad-content { margin-top: 10px; }
            .confidence { color: #666; font-size: 0.9em; }
        </style>
    </head>
    <body>
        <h1>🚀 Smart Ad-Bidding RL Demo</h1>
        
        <div class="user-form">
            <h3>User Profile</h3>
            <label>User ID: <input type="text" id="userId" value="demo_user_001"></label><br><br>
            <label>Age: <input type="number" id="age" value="25"></label><br><br>
            <label>Location: <input type="text" id="location" value="New York, NY"></label><br><br>
            <button onclick="getPersonalizedAd()">Get Personalized Ad</button>
        </div>
        
        <div id="adContainer" class="ad-container" style="display:none;">
            <h3>Recommended Ad</h3>
            <div id="adContent"></div>
        </div>

        <script>
            async function getPersonalizedAd() {
                const userId = document.getElementById('userId').value;
                const age = parseInt(document.getElementById('age').value);
                const location = document.getElementById('location').value;
                
                try {
                    const response = await fetch('/api/get-ad', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ userId, age, location, sessionId: 'demo_session' })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        const ad = data.ad;
                        document.getElementById('adContent').innerHTML = \`
                            <h4>\${ad.title}</h4>
                            <p>\${ad.description}</p>
                            <button onclick="trackClick('\${userId}', '\${ad.id}', '\${ad.recommendation.type}')">\${ad.cta}</button>
                            <div class="confidence">
                                Confidence: \${(ad.recommendation.confidence * 100).toFixed(1)}%
                                | Type: \${ad.recommendation.type}
                                | Cached: \${ad.recommendation.cached ? 'Yes' : 'No'}
                            </div>
                        \`;
                        document.getElementById('adContainer').style.display = 'block';
                    } else {
                        alert('Error: ' + data.error);
                    }
                } catch (error) {
                    alert('Request failed: ' + error.message);
                }
            }
            
            async function trackClick(userId, adId, adType) {
                try {
                    await fetch('/api/track-click', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ userId, adId, adType, sessionId: 'demo_session' })
                    });
                    alert('🎯 Click tracked! In production, this would redirect to: ' + adId);
                } catch (error) {
                    console.error('Failed to track click:', error);
                }
            }
        </script>
    </body>
    </html>
    `);
});

// Error handling middleware
app.use((error, req, res, next) => {
    console.error('Server error:', error);
    res.status(500).json({ 
        error: 'Internal server error',
        message: error.message 
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`🚀 Express server running on port ${PORT}`);
    console.log(`📊 Demo available at: http://localhost:${PORT}/demo`);
    console.log(`🔗 API endpoints:`);
    console.log(`   POST /api/get-ad - Get personalized ad`);
    console.log(`   POST /api/batch-ads - Batch recommendations`);
    console.log(`   POST /api/track-click - Track ad clicks`);
    console.log(`   GET /health - Health check`);
    console.log(`   GET /api/model-info - RL model information`);
});

module.exports = app;