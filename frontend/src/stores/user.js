import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/utils/api'
import { useNotificationsStore } from './notifications'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  
  const isLoggedIn = computed(() => !!user.value && !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const username = computed(() => user.value?.username || '')
  const points = computed(() => user.value?.points || 0)
  
  const notificationsStore = useNotificationsStore()
  
  async function login(credentials) {
    try {
      const response = await api.post('/api/login', credentials)
      const data = response.data
      
      user.value = data.user
      token.value = 'logged_in'
      localStorage.setItem('token', token.value)
      localStorage.setItem('user', JSON.stringify(data.user))
      
      notificationsStore.connect(data.user.id)
      
      return { success: true }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.error || '登录失败' 
      }
    }
  }
  
  async function register(userData) {
    try {
      const response = await api.post('/api/register', userData)
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.error || '注册失败' 
      }
    }
  }
  
  async function logout() {
    try {
      await api.post('/api/logout')
    } catch (error) {
      console.log('Logout API call failed, but proceeding with local logout')
    }
    
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    
    notificationsStore.disconnect()
  }
  
  async function fetchCurrentUser() {
    if (!token.value) {
      const savedUser = localStorage.getItem('user')
      if (savedUser) {
        user.value = JSON.parse(savedUser)
        notificationsStore.connect(user.value.id)
        return true
      }
      return false
    }
    
    try {
      const response = await api.get('/api/users/me')
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      notificationsStore.connect(user.value.id)
      return true
    } catch (error) {
      token.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      return false
    }
  }
  
  function initialize() {
    const savedToken = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')
    
    if (savedToken && savedUser) {
      token.value = savedToken
      user.value = JSON.parse(savedUser)
      notificationsStore.connect(user.value.id)
    }
  }
  
  return {
    user,
    token,
    isLoggedIn,
    isAdmin,
    username,
    points,
    login,
    register,
    logout,
    fetchCurrentUser,
    initialize
  }
})
