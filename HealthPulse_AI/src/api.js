// API Configuration for HealthPulse AI
const API_CONFIG = {
  BASE_URL: 'http://127.0.0.1:8000',
  ENDPOINTS: {
    ROOT: '/',
    ANALYZE: '/api/analyze',
    CHAT: '/api/chat',
    SESSIONS: '/api/sessions',
    STAFF_DATA: '/api/hospital-data/staff',
    EQUIPMENT_DATA: '/api/hospital-data/equipment',
    QUICK_ANALYSIS: '/api/quick-analysis'
  },
  TIMEOUT: 30000, // 30 seconds
}

// API Helper Functions
export const apiHelpers = {
  // Build full URL
  buildUrl: (endpoint) => `${API_CONFIG.BASE_URL}${endpoint}`,
  
  // Check API health
  checkHealth: async () => {
    try {
      const response = await fetch(apiHelpers.buildUrl(API_CONFIG.ENDPOINTS.ROOT), {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' }
      })
      return response.ok
    } catch (error) {
      return false
    }
  },
  
  // Analyze hospital
  analyzeHospital: async (hospitalName) => {
    const response = await fetch(apiHelpers.buildUrl(API_CONFIG.ENDPOINTS.ANALYZE), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ hospital_name: hospitalName }),
    })
    
    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Analysis failed')
    }
    
    return response.json()
  },
  
  // Send chat message
  sendChatMessage: async (sessionId, message, hospitalName) => {
    const response = await fetch(apiHelpers.buildUrl(API_CONFIG.ENDPOINTS.CHAT), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        message: message,
        hospital_name: hospitalName
      }),
    })
    
    if (!response.ok) {
      let errorMessage = 'Chat failed'
      try {
        const errorData = await response.json()
        errorMessage = errorData.detail || `Chat failed with status ${response.status}`
      } catch (e) {
        errorMessage = `Chat failed with status ${response.status}: ${response.statusText}`
      }
      throw new Error(errorMessage)
    }
    
    return response.json()
  },
  
  // Get hospital staff data
  getStaffData: async () => {
    const response = await fetch(apiHelpers.buildUrl(API_CONFIG.ENDPOINTS.STAFF_DATA))
    
    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Failed to fetch staff data')
    }
    
    return response.json()
  },
  
  // Get hospital equipment data
  getEquipmentData: async () => {
    const response = await fetch(apiHelpers.buildUrl(API_CONFIG.ENDPOINTS.EQUIPMENT_DATA))
    
    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Failed to fetch equipment data')
    }
    
    return response.json()
  }
}

export default API_CONFIG