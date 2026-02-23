import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/v1',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加 JWT Token 或 API Key
api.interceptors.request.use(
  (config) => {
    // 直接从 localStorage 读取 token，避免在拦截器中调用 useAuthStore()
    const jwtToken = localStorage.getItem('sprite_jwt_token')
    const apiKey = localStorage.getItem('sprite_api_key')

    if (jwtToken) {
      config.headers['Authorization'] = `Bearer ${jwtToken}`
    } else if (apiKey) {
      config.headers['X-API-Key'] = apiKey
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 错误处理
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const { status, data } = error.response

      switch (status) {
        case 401:
          console.error('Unauthorized: Invalid API Key')
          break
        case 403:
          console.error('Forbidden: Access denied')
          break
        case 404:
          console.error('Not Found:', data?.detail || 'Resource not found')
          break
        case 429:
          console.error('Rate Limited: Too many requests')
          break
        case 500:
          console.error('Server Error:', data?.detail || 'Internal server error')
          break
        default:
          console.error('API Error:', data?.detail || error.message)
      }
    } else if (error.request) {
      console.error('Network Error: Unable to reach server')
    } else {
      console.error('Request Error:', error.message)
    }

    return Promise.reject(error)
  }
)

export default api
