import api from './index'
import type { User, UserCreate, UserLogin, UserUpdate, TokenResponse } from './types/user'

export const userApi = {
  /**
   * Register a new user
   */
  async register(data: UserCreate): Promise<TokenResponse> {
    const response = await api.post('/auth/register', data)
    return response.data
  },

  /**
   * Login user
   */
  async login(data: UserLogin): Promise<TokenResponse> {
    const response = await api.post('/auth/login', data)
    return response.data
  },

  /**
   * Get current user profile
   */
  async getMe(): Promise<User> {
    const response = await api.get('/auth/me')
    return response.data
  },

  /**
   * Update current user profile
   */
  async updateMe(data: UserUpdate): Promise<User> {
    const response = await api.put('/auth/me', data)
    return response.data
  },

  /**
   * Get user profile by ID
   */
  async getUserProfile(userId: string): Promise<User> {
    const response = await api.get(`/users/${userId}`)
    return response.data
  }
}
