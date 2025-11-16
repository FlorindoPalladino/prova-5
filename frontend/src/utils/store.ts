/**
 * Zustand store per stato globale dell'applicazione.
 */

import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: number
  email: string
  full_name: string | null
  tier: string
  credits_remaining: number
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  setAuth: (user: User, token: string) => void
  logout: () => void
}

interface DreamState {
  currentExperience: any | null
  isPlaying: boolean
  currentPhase: string
  setCurrentExperience: (exp: any) => void
  setIsPlaying: (playing: boolean) => void
  setCurrentPhase: (phase: string) => void
  clearExperience: () => void
}

interface UIState {
  isLoading: boolean
  error: string | null
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

// Auth Store
export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      setAuth: (user, token) =>
        set({ user, token, isAuthenticated: true }),
      logout: () =>
        set({ user: null, token: null, isAuthenticated: false }),
    }),
    {
      name: 'dreamseed-auth',
    }
  )
)

// Dream Experience Store
export const useDreamStore = create<DreamState>((set) => ({
  currentExperience: null,
  isPlaying: false,
  currentPhase: 'idle',
  setCurrentExperience: (exp) => set({ currentExperience: exp }),
  setIsPlaying: (playing) => set({ isPlaying: playing }),
  setCurrentPhase: (phase) => set({ currentPhase: phase }),
  clearExperience: () =>
    set({
      currentExperience: null,
      isPlaying: false,
      currentPhase: 'idle',
    }),
}))

// UI Store
export const useUIStore = create<UIState>((set) => ({
  isLoading: false,
  error: null,
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
}))
