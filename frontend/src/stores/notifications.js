import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { io } from 'socket.io-client'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'

export const useNotificationsStore = defineStore('notifications', () => {
  const socket = ref(null)
  const notifications = ref([])
  const unreadCount = computed(() => 
    notifications.value.filter(n => !n.is_read).length
  )
  
  function connect(userId) {
    if (socket.value?.connected) {
      return
    }
    
    socket.value = io({
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000
    })
    
    socket.value.on('connect', () => {
      console.log('WebSocket connected')
      socket.value.emit('join_user_room', { user_id: userId })
    })
    
    socket.value.on('disconnect', () => {
      console.log('WebSocket disconnected')
    })
    
    socket.value.on('notification', (data) => {
      notifications.value.unshift({
        ...data,
        is_read: false
      })
      
      ElMessage({
        type: data.type === 'warning' ? 'warning' : data.type === 'error' ? 'error' : 'info',
        message: data.title,
        duration: 5000
      })
    })
    
    socket.value.on('connected', (data) => {
      console.log('Connected to server:', data)
    })
    
    socket.value.on('room_joined', (data) => {
      console.log('Joined room:', data)
    })
  }
  
  function disconnect() {
    if (socket.value) {
      socket.value.disconnect()
      socket.value = null
    }
  }
  
  async function fetchNotifications() {
    try {
      const response = await api.get('/api/notifications')
      notifications.value = response.data
    } catch (error) {
      console.error('Failed to fetch notifications:', error)
    }
  }
  
  async function markAsRead(notificationId) {
    try {
      await api.post(`/api/notifications/${notificationId}/read`)
      const notification = notifications.value.find(n => n.id === notificationId)
      if (notification) {
        notification.is_read = true
      }
    } catch (error) {
      console.error('Failed to mark notification as read:', error)
    }
  }
  
  async function markAllAsRead() {
    for (const notification of notifications.value) {
      if (!notification.is_read) {
        await markAsRead(notification.id)
      }
    }
  }
  
  return {
    socket,
    notifications,
    unreadCount,
    connect,
    disconnect,
    fetchNotifications,
    markAsRead,
    markAllAsRead
  }
})
