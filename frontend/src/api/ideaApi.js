import apiClient from './client';

/**
 * Idea and Market Analysis API Service Client
 * Handles communication with backend validation, health, and search routes.
 */

export const ideaApi = {
  /**
   * Health Check: Verify backend reachability
   */
  checkHealth: async () => {
    return apiClient.get('/health/');
  },

  /**
   * Submit Idea for Multi-Agent Validation
   * @param {Object} ideaData - Startup idea payload
   */
  validateIdea: async (ideaData) => {
    return apiClient.post('/idea/validate', ideaData);
  },

  /**
   * Retrieve Historical Validation Report by ID
   * @param {string} ideaId - Unique report ID
   */
  getValidationReport: async (ideaId) => {
    return apiClient.get(`/idea/${ideaId}`);
  },

  /**
   * Execute Direct Market Search via Tavily
   * @param {string} query - Search term
   * @param {number} maxResults - Max items
   */
  searchMarket: async (query, maxResults = 5) => {
    return apiClient.post('/search/market', { query, max_results: maxResults });
  },

  /**
   * Ask Follow-Up Questions to Conversational Advisor
   * Uses cached server-side PipelineContext (never re-runs upstream agents)
   * @param {Object} payload - { session_id, message, report_context? }
   */
  askAdvisor: async (payload) => {
    return apiClient.post('/advisor/chat', payload);
  },

  /**
   * Retrieve existing conversation history for an Advisor session
   * @param {string} sessionId - Validation report/session ID
   */
  getAdvisorSession: async (sessionId) => {
    return apiClient.get(`/advisor/session/${encodeURIComponent(sessionId)}`);
  },

  /**
   * Clear recorded conversation history for an Advisor session
   * @param {string} sessionId - Validation report/session ID
   */
  clearAdvisorSession: async (sessionId) => {
    return apiClient.delete(`/advisor/session/${encodeURIComponent(sessionId)}`);
  },

  /**
   * Submit optional report quality & accuracy feedback
   * @param {Object} payload - { report_id, helpful, rating?, inaccurate_sections?, comment? }
   */
  submitFeedback: async (payload) => {
    return apiClient.post('/feedback/', payload);
  },
};

export default ideaApi;
