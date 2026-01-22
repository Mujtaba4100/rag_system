import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      
      // Login action
      login: (userData, token) => {
        set({
          user: userData,
          token: token,
          isAuthenticated: true,
        })
      },
      
      // Logout action
      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
        })
      },
      
      // Update user data
      updateUser: (userData) => {
        set({ user: { ...get().user, ...userData } })
      },
      
      // Check if user is admin
      isAdmin: () => {
        return get().user?.role === 'ADMIN'
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
