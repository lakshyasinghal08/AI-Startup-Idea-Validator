import axios from 'axios';

/**
 * Centralized Axios client configured with base URL and response interceptors.
 * Designed to cleanly handle development proxies and production Vercel/Render deployments.
 * Harmonizes base URL to ensure clean path resolution whether env variable has /api/v1 or not.
 */
const rawBaseUrl = import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || '';
const cleanBaseUrl = rawBaseUrl.replace(/\/+$/, '');
const API_BASE_URL = cleanBaseUrl ? (cleanBaseUrl.endsWith('/api/v1') ? cleanBaseUrl : `${cleanBaseUrl}/api/v1`) : '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 240000, // 240s timeout for 7-stage multi-agent LLM reasoning and real-time web searches
});

// Request Interceptor: Attach authentication tokens or headers in future milestones
apiClient.interceptors.request.use(
  (config) => {
    // Milestone 5: Attach Authorization: Bearer <token>
    return config;
  },
  (error) => Promise.reject(error)
);

// Response Interceptor: Standardize API responses and error formatting
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status;
    const isTimeout = error.code === 'ECONNABORTED' || /timeout/i.test(error.message || '');
    const isNetwork = !error.response && /network error|failed to fetch/i.test(error.message || '');

    let friendlyMessage =
      error.response?.data?.error ||
      error.response?.data?.message ||
      error.response?.data?.detail ||
      error.message ||
      'An unexpected error occurred';

    let category = 'server';
    if (isTimeout) {
      category = 'timeout';
      friendlyMessage =
        'Analysis timed out while waiting for multi-agent synthesis. Your input is preserved — please retry.';
    } else if (isNetwork) {
      category = 'network';
      friendlyMessage =
        'Unable to reach the validation backend. Confirm the API server is running and reachable, then retry.';
    } else if (status === 429) {
      category = 'rate_limit';
      friendlyMessage =
        'AI provider rate limit reached momentarily. Wait 15 seconds and click Retry.';
    } else if (status === 400 || status === 422) {
      category = 'validation';
    }

    const errorPayload = {
      message: friendlyMessage,
      category,
      status,
      errors: error.response?.data?.errors || null,
    };
    return Promise.reject(errorPayload);
  }
);

export default apiClient;
