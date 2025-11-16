/**
 * Client API per comunicazione con backend DreamSeed.
 */

import axios from 'axios'
import { useAuthStore } from '../utils/store'

const API_BASE_URL = '/api/v1'

// Axios instance con interceptors
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor: aggiungi token
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor: gestisci errori
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token scaduto o invalido
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ====== AUTH API ======

export const authApi = {
  register: async (email: string, password: string, fullName?: string) => {
    const response = await api.post('/auth/register', {
      email,
      password,
      full_name: fullName,
    })
    return response.data
  },

  login: async (email: string, password: string) => {
    const formData = new FormData()
    formData.append('username', email)
    formData.append('password', password)

    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
    return response.data
  },

  getMe: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },

  logout: async () => {
    const response = await api.post('/auth/logout')
    return response.data
  },
}

// ====== DREAMS API ======

export const dreamsApi = {
  generate: async (prompt: string, durationSeconds?: number) => {
    const response = await api.post('/dreams/generate', {
      prompt,
      duration_seconds: durationSeconds,
    })
    return response.data
  },

  list: async (skip = 0, limit = 20, category?: string) => {
    const params: any = { skip, limit }
    if (category) params.category = category

    const response = await api.get('/dreams/', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await api.get(`/dreams/${id}`)
    return response.data
  },

  getPayload: async (id: number) => {
    const response = await api.get(`/dreams/${id}/payload`)
    return response.data
  },

  delete: async (id: number) => {
    const response = await api.delete(`/dreams/${id}`)
    return response.data
  },

  getCategories: async () => {
    const response = await api.get('/dreams/categories/list')
    return response.data
  },
}

export default api
