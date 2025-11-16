/**
 * Next.js Integration Example
 * Smart Ad-Bidding RL System for Next.js applications
 */

// pages/api/ads/recommend.js
export default async function handler(req, res) {
    if (req.method !== 'POST') {
        return res.status(405).json({ error: 'Method not allowed' });
    }

    try {
        const { userId, userAgent, ipAddress } = req.body;
        
        // Extract user info from request
        const userProfile = await getUserProfile(req, userId);
        
        // Get ad recommendation
        const recommendation = await getAdRecommendation(userProfile);
        
        res.status(200).json({
            success: true,
            recommendation,
            timestamp: new Date().toISOString()
        });
        
    } catch (error) {
        console.error('Ad recommendation error:', error);
        res.status(500).json({ 
            error: 'Failed to get recommendation',
            fallback: 'show_ad_B' 
        });
    }
}

// lib/adService.js
import axios from 'axios';

class NextJsAdService {
    constructor() {
        this.apiUrl = process.env.RL_API_URL || 'http://localhost:8000';
        this.timeout = 100; // 100ms for SSR performance
        
        this.client = axios.create({
            baseURL: this.apiUrl,
            timeout: this.timeout,
            headers: { 'Content-Type': 'application/json' }
        });
    }

    async getRecommendation(userProfile) {
        try {
            const response = await this.client.post('/get-recommendation', {
                user_age_group: this.mapAgeToGroup(userProfile.age),
                user_location: this.mapLocationToType(userProfile.location),
                time_of_day: this.getCurrentTimePeriod()
            });
            
            return response.data;
        } catch (error) {
            console.error('RL API Error:', error.message);
            return {
                recommended_ad: 'show_ad_B',
                action_id: 1,
                confidence: 0.5,
                fallback: true
            };
        }
    }

    mapAgeToGroup(age) {
        if (!age) return 'adult';
        if (age < 20) return 'teen';
        if (age < 60) return 'adult';
        return 'senior';
    }

    mapLocationToType(location) {
        if (!location) return 'urban';
        
        const locationLower = location.toLowerCase();
        if (locationLower.includes('city') || locationLower.includes('urban')) {
            return 'urban';
        }
        if (locationLower.includes('rural') || locationLower.includes('country')) {
            return 'rural';
        }
        return 'suburban';
    }

    getCurrentTimePeriod() {
        const hour = new Date().getHours();
        if (hour >= 6 && hour < 12) return 'morning';
        if (hour >= 12 && hour < 18) return 'afternoon';
        return 'night';
    }
}

export const adService = new NextJsAdService();

// components/PersonalizedAd.jsx
import { useState, useEffect } from 'react';
import { adService } from '../lib/adService';

const PersonalizedAd = ({ userId, userProfile }) => {
    const [ad, setAd] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchAd = async () => {
            try {
                setLoading(true);
                const recommendation = await fetch('/api/ads/recommend', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ userId, userProfile })
                });
                
                const data = await recommendation.json();
                
                if (data.success) {
                    setAd(data.recommendation);
                } else {
                    throw new Error(data.error);
                }
            } catch (err) {
                setError(err.message);
                // Set fallback ad
                setAd({
                    recommended_ad: 'show_ad_B',
                    fallback: true
                });
            } finally {
                setLoading(false);
            }
        };

        if (userId) {
            fetchAd();
        }
    }, [userId, userProfile]);

    const handleAdClick = async (adType) => {
        try {
            // Track click
            await fetch('/api/ads/track-click', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    userId, 
                    adType, 
                    timestamp: new Date().toISOString() 
                })
            });
            
            // Redirect or handle click
            console.log('Ad clicked:', adType);
        } catch (error) {
            console.error('Failed to track click:', error);
        }
    };

    if (loading) {
        return <div className="ad-skeleton">Loading personalized ad...</div>;
    }

    if (error && !ad) {
        return <div className="ad-error">Unable to load ad</div>;
    }

    const adContent = getAdContent(ad.recommended_ad);

    return (
        <div className="personalized-ad">
            <div className="ad-content">
                <h3>{adContent.title}</h3>
                <p>{adContent.description}</p>
                <button 
                    onClick={() => handleAdClick(ad.recommended_ad)}
                    className="ad-cta-button"
                >
                    {adContent.cta}
                </button>
            </div>
            
            {process.env.NODE_ENV === 'development' && (
                <div className="ad-debug">
                    <small>
                        Type: {ad.recommended_ad} | 
                        Confidence: {(ad.confidence * 100).toFixed(1)}% |
                        {ad.fallback && ' Fallback'}
                    </small>
                </div>
            )}
        </div>
    );
};

function getAdContent(adType) {
    const content = {
        'show_ad_A': {
            title: 'Premium Sale',
            description: '30% off premium products',
            cta: 'Shop Now'
        },
        'show_ad_B': {
            title: 'Limited Offer',
            description: 'Flash sale - 50% off',
            cta: 'Get Deal'
        },
        'show_ad_C': {
            title: 'New Arrivals',
            description: 'Latest collection',
            cta: 'Explore'
        }
    };
    
    return content[adType] || content['show_ad_B'];
}

export default PersonalizedAd;

// pages/index.js - Usage example
import PersonalizedAd from '../components/PersonalizedAd';

export default function Home() {
    const userProfile = {
        age: 25,
        location: 'New York, NY'
    };

    return (
        <div>
            <h1>Welcome to Our Store</h1>
            
            {/* Personalized ad component */}
            <PersonalizedAd 
                userId="user_123" 
                userProfile={userProfile} 
            />
            
            {/* Rest of your page content */}
        </div>
    );
}

// Server-side rendering example
export async function getServerSideProps(context) {
    const { req } = context;
    
    // Extract user info from request
    const userProfile = {
        age: req.cookies.userAge || null,
        location: req.headers['cf-ipcountry'] || 'unknown' // Cloudflare country
    };
    
    // Pre-fetch ad recommendation for faster rendering
    try {
        const recommendation = await adService.getRecommendation(userProfile);
        
        return {
            props: {
                userProfile,
                initialAd: recommendation
            }
        };
    } catch (error) {
        return {
            props: {
                userProfile,
                initialAd: null
            }
        };
    }
}