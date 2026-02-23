// User types
export interface User {
  id: string
  username: string
  email: string
  display_name: string | null
  bio: string | null
  avatar_url: string | null
  created_at: string
}

export interface UserCreate {
  username: string
  email: string
  password: string
  display_name?: string | null
}

export interface UserLogin {
  username: string
  password: string
}

export interface UserUpdate {
  display_name?: string | null
  bio?: string | null
  avatar_url?: string | null
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}
