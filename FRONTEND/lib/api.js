/**
 * API Service for PR Review Agent Frontend
 * Handles all communication with the Python backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

/**
 * Generic API request handler
 */
async function apiRequest(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const defaultOptions = {
    headers: {
      'Content-Type': 'application/json',
    },
  };
  
  const mergedOptions = {
    ...defaultOptions,
    ...options,
    headers: {
      ...defaultOptions.headers,
      ...options.headers,
    },
  };
  
  try {
    const response = await fetch(url, mergedOptions);
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new ApiError(
        errorData.detail || `HTTP ${response.status}: ${response.statusText}`,
        response.status,
        errorData
      );
    }
    
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      return await response.json();
    }
    
    return await response.text();
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    
    // Network or other errors
    throw new ApiError(
      `Network error: ${error.message}`,
      0,
      { originalError: error }
    );
  }
}

/**
 * API service object with all endpoints
 */
export const apiService = {
  // Health check
  async healthCheck() {
    return apiRequest('/health');
  },

  // Get all reviews
  async getReviews() {
    return apiRequest('/reviews');
  },

  // Get specific review details
  async getReviewDetails(reviewId) {
    return apiRequest(`/reviews/${reviewId}`);
  },

  // Start PR analysis
  async analyzepr(serverType, repoOwner, repoName, prNumber, aiEnabled = false) {
    return apiRequest('/analyze', {
      method: 'POST',
      body: JSON.stringify({
        server_type: serverType,
        repo_owner: repoOwner,
        repo_name: repoName,
        pr_number: prNumber,
        ai_enabled: aiEnabled,
      }),
    });
  },

  // Get analysis status
  async getAnalysisStatus(jobId) {
    return apiRequest(`/analyze/${jobId}/status`);
  },

  // Delete review
  async deleteReview(reviewId) {
    return apiRequest(`/reviews/${reviewId}`, {
      method: 'DELETE',
    });
  },

  // Get dashboard statistics
  async getStats() {
    return apiRequest('/stats');
  },
};


/**
 * Helper to check if backend is available
 */
export async function checkBackendHealth() {
  try {
    await apiService.healthCheck();
    return true;
  } catch (error) {
    console.warn('Backend health check failed:', error.message);
    return false;
  }
}

/**
 * Format API errors for display
 */
export function formatApiError(error) {
  if (error instanceof ApiError) {
    if (error.status === 0) {
      return 'Unable to connect to the server. Please check if the backend is running.';
    }
    return error.message;
  }
  
  return error.message || 'An unexpected error occurred';
}

export { ApiError };
