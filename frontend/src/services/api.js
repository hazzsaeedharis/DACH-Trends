import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 10000,
})

export const trendsApi = {
  // Get latest trends
  getLatest: async (params = {}) => {
    const { data } = await api.get('/api/trends/latest', { params })
    return data
  },

  // Get trend history
  getHistory: async (days = 7, source = null) => {
    const { data } = await api.get('/api/trends/history', {
      params: { days, source: source || undefined }
    })
    return data
  },

  // Get trends by date
  getByDate: async (date, source = null) => {
    const { data } = await api.get(`/api/trends/${date}`, {
      params: { source: source || undefined }
    })
    return data
  },

  // Get trends by industry
  getByIndustry: async (industry, days = 7) => {
    const { data } = await api.get(`/api/trends/industry/${industry}`, {
      params: { days }
    })
    return data
  },

  // Get spike events
  getSpikes: async (days = 7) => {
    const { data } = await api.get('/api/spikes', { params: { days } })
    return data
  },

  // Get analytics
  getAnalytics: async (days = 7) => {
    const { data } = await api.get('/api/analytics', { params: { days } })
    return data
  },

  // Get available sources
  getSources: async () => {
    const { data } = await api.get('/api/sources')
    return data
  },

  // Get industries
  getIndustries: async () => {
    const { data } = await api.get('/api/industries')
    return data
  },

  // Trigger collection manually
  triggerCollection: async () => {
    const { data } = await api.post('/api/collect')
    return data
  },
}

export default api

