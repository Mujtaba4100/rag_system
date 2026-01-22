import axios from 'axios'
import { useAuthStore } from '../store/authStore'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid, logout user
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ============ AUTH API ============
export const authApi = {
  login: async (username, password) => {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)
    
    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },
  
  register: async (username, email, password) => {
    const response = await api.post('/auth/register', {
      username,
      email,
      password,
    })
    return response.data
  },
  
  getMe: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },
}

// ============ PDF API ============
export const pdfApi = {
  upload: async (file, isPublic = false) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('is_public', isPublic.toString())
    
    const response = await api.post('/pdf/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },
  
  ingest: async (pdfId) => {
    const response = await api.post('/pdf/ingest', { pdf_id: pdfId })
    return response.data
  },
  
  list: async (includePublic = true) => {
    const response = await api.get('/pdf/list', {
      params: { include_public: includePublic },
    })
    return response.data
  },
  
  get: async (pdfId) => {
    const response = await api.get(`/pdf/${pdfId}`)
    return response.data
  },
  
  delete: async (pdfId) => {
    const response = await api.delete(`/pdf/${pdfId}`)
    return response.data
  },
  
  getDownloadUrl: async (pdfId) => {
    const response = await api.get(`/pdf/${pdfId}/download-url`)
    return response.data
  },
}

// ============ CHAT API ============
export const chatApi = {
  ask: async (message, sessionId = null, pdfIds = null) => {
    const response = await api.post('/chat/ask', {
      message,
      session_id: sessionId,
      pdf_ids: pdfIds,
    })
    return response.data
  },
  
  getHistory: async (sessionId = null, limit = 50, offset = 0) => {
    const response = await api.get('/chat/history', {
      params: { session_id: sessionId, limit, offset },
    })
    return response.data
  },
  
  getSessions: async () => {
    const response = await api.get('/chat/sessions')
    return response.data
  },
}

// ============ ADMIN API ============
export const adminApi = {
  listUsers: async () => {
    const response = await api.get('/admin/users')
    return response.data
  },
  
  resetPassword: async (userId, newPassword) => {
    const response = await api.post('/admin/reset-password', {
      user_id: userId,
      new_password: newPassword,
    })
    return response.data
  },
  
  getStats: async () => {
    const response = await api.get('/admin/stats')
    return response.data
  },
  
  deleteUser: async (userId) => {
    const response = await api.delete(`/admin/users/${userId}`)
    return response.data
  },
  
  updateUserRole: async (userId, role) => {
    const response = await api.put(`/admin/users/${userId}/role`, null, {
      params: { role },
    })
    return response.data
  },
}

export default api
