"use client";

import { apiService, checkBackendHealth, formatApiError } from './api';
import { mockReviews } from './data';

/**
 * Data service that handles both real API data and fallback to mock data
 */
class DataService {
  constructor() {
    this.useBackend = true;
    this.backendAvailable = null;
  }

  async checkBackendAvailability() {
    if (this.backendAvailable === null) {
      this.backendAvailable = await checkBackendHealth();
      console.log('Backend availability:', this.backendAvailable);
    }
    return this.backendAvailable;
  }

  async getReviews() {
    try {
      const backendAvailable = await this.checkBackendAvailability();
      
      if (backendAvailable && this.useBackend) {
        console.log('Fetching reviews from backend...');
        const reviews = await apiService.getReviews();
        
        // If backend has no data, fall back to mock data for demo
        if (reviews.length === 0) {
          console.log('No backend data, using mock data for demo');
          return this.transformMockData(mockReviews);
        }
        
        return reviews;
      } else {
        console.log('Using mock data (backend unavailable)');
        return this.transformMockData(mockReviews);
      }
    } catch (error) {
      console.error('Error fetching reviews:', formatApiError(error));
      console.log('Falling back to mock data');
      return this.transformMockData(mockReviews);
    }
  }

  async getReviewDetails(reviewId) {
    try {
      const backendAvailable = await this.checkBackendAvailability();
      
      if (backendAvailable && this.useBackend) {
        console.log(`Fetching review details for ${reviewId} from backend...`);
        return await apiService.getReviewDetails(reviewId);
      } else {
        console.log(`Using mock data for review ${reviewId}`);
        const mockReview = mockReviews.find(r => r.id === reviewId);
        if (!mockReview) {
          throw new Error('Review not found');
        }
        return this.transformMockReviewDetails(mockReview);
      }
    } catch (error) {
      console.error('Error fetching review details:', formatApiError(error));
      
      // Try mock data as fallback
      const mockReview = mockReviews.find(r => r.id === reviewId);
      if (mockReview) {
        console.log('Falling back to mock data for review details');
        return this.transformMockReviewDetails(mockReview);
      }
      
      throw error;
    }
  }

  async getStats() {
    try {
      const backendAvailable = await this.checkBackendAvailability();
      
      if (backendAvailable && this.useBackend) {
        console.log('Fetching stats from backend...');
        return await apiService.getStats();
      } else {
        console.log('Calculating stats from mock data');
        return this.calculateMockStats();
      }
    } catch (error) {
      console.error('Error fetching stats:', formatApiError(error));
      console.log('Falling back to mock stats');
      return this.calculateMockStats();
    }
  }

  async analyzepr(serverType, repoOwner, repoName, prNumber, aiEnabled = false) {
    const backendAvailable = await this.checkBackendAvailability();
    
    if (!backendAvailable || !this.useBackend) {
      throw new Error('Backend is not available for PR analysis');
    }

    console.log(`Starting analysis for ${serverType}:${repoOwner}/${repoName}#${prNumber}`);
    return await apiService.analyzepr(serverType, repoOwner, repoName, prNumber, aiEnabled);
  }

  async deleteReview(reviewId) {
    const backendAvailable = await this.checkBackendAvailability();
    
    if (backendAvailable && this.useBackend) {
      return await apiService.deleteReview(reviewId);
    } else {
      // For mock data, we can't actually delete, so just return success
      console.log(`Mock delete for review ${reviewId}`);
      return { message: 'Review deleted (mock)' };
    }
  }

  // Transform mock data to match API format
  transformMockData(mockReviews) {
    return mockReviews.map(review => ({
      id: review.id,
      repository: review.repository,
      pr_number: review.prNumber,
      pr_title: review.prTitle,
      author: review.author,
      status: review.status,
      score: review.score,
      summary: review.summary,
      timestamp: new Date(review.timestamp),
      comments_count: review.comments ? review.comments.length : 0
    }));
  }

  transformMockReviewDetails(mockReview) {
    return {
      id: mockReview.id,
      repository: mockReview.repository,
      pr_number: mockReview.prNumber,
      pr_title: mockReview.prTitle,
      author: mockReview.author,
      status: mockReview.status,
      score: mockReview.score,
      summary: mockReview.summary,
      timestamp: new Date(mockReview.timestamp),
      comments: mockReview.comments || [],
      metrics: {
        overall_score: mockReview.score,
        security_score: Math.min(10, mockReview.score + 0.5),
        complexity_score: Math.min(10, mockReview.score + 0.3),
        maintainability_score: Math.min(10, mockReview.score + 0.2),
        style_score: Math.min(10, mockReview.score + 0.1),
        performance_score: Math.min(10, mockReview.score - 0.1),
        lines_of_code: Math.floor(Math.random() * 500) + 100
      },
      recommendations: [
        'Address high severity issues before merging',
        'Consider adding more unit tests',
        'Review code complexity in main functions'
      ],
      ai_suggestions: [
        'Consider using more descriptive variable names',
        'Extract complex logic into separate functions',
        'Add error handling for edge cases'
      ]
    };
  }

  calculateMockStats() {
    const reviews = mockReviews;
    const total = reviews.length;
    const scores = reviews.map(r => r.score);
    const average_score = scores.reduce((a, b) => a + b, 0) / total;
    const approved = reviews.filter(r => r.status === 'Approved').length;
    const approval_rate = (approved / total) * 100;

    return {
      total,
      average_score: Math.round(average_score * 100) / 100,
      approved,
      approval_rate: Math.round(approval_rate * 10) / 10
    };
  }

  // Toggle between backend and mock data (for testing)
  toggleBackendUsage() {
    this.useBackend = !this.useBackend;
    this.backendAvailable = null; // Reset availability check
    console.log(`Backend usage toggled: ${this.useBackend}`);
  }

  isUsingBackend() {
    return this.useBackend && this.backendAvailable;
  }
}

// Export singleton instance
export const dataService = new DataService();
export default dataService;
