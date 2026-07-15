import axios from 'axios'
import router from "@/router"
import { useAuthStore } from "@/stores/auth"

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 30000
})

request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    
    // 处理 401 未授权错误（token 过期或无效）
    if (error.response && error.response.status === 401) {
      const authStore = useAuthStore()
      authStore.clearAuth()
      // 避免在登录页重复跳转
      if (router.currentRoute.value.path !== '/login') {
        router.push('/login')
      }
    }
    
    return Promise.reject(error)
  }
)

export default request