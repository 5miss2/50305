import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

let isRefreshing = false
let requests = []

request.interceptors.request.use(
  (config) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  (response) => {
    return response.data
  },
  async (error) => {
    const userStore = useUserStore()
    const originalRequest = error.config
    
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 400:
          ElMessage.error(data.error || '请求参数错误')
          break
        case 401:
          if (originalRequest.url === '/auth/refresh') {
            userStore.logout()
            router.push('/login')
            ElMessage.error('登录已过期，请重新登录')
            return Promise.reject(error)
          }
          
          if (!isRefreshing) {
            isRefreshing = true
            
            try {
              await userStore.refreshTokenAction()
              
              requests.forEach((cb) => cb())
              requests = []
              
              return request(originalRequest)
            } catch (refreshError) {
              userStore.logout()
              router.push('/login')
              ElMessage.error('登录已过期，请重新登录')
              return Promise.reject(refreshError)
            } finally {
              isRefreshing = false
            }
          } else {
            return new Promise((resolve) => {
              requests.push(() => {
                resolve(request(originalRequest))
              })
            })
          }
        case 403:
          ElMessage.error('没有权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error(data.error || '服务器内部错误')
          break
        default:
          ElMessage.error(data.error || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    
    return Promise.reject(error)
  }
)

export default request
