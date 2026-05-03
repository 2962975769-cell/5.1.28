<template>
  <div class="notifications-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><Bell /></el-icon>
      通知中心
      <div class="title-actions">
        <el-button type="primary" link size="small" @click="markAllRead" v-if="unreadCount > 0">
          <el-icon><Check /></el-icon>
          全部已读
        </el-button>
      </div>
    </div>

    <el-row :gutter="24">
      <el-col :span="18">
        <div class="card-section">
          <el-tabs v-model="activeTab">
            <el-tab-pane :label="`全部 (${notifications.length})`" name="all">
              <div class="notifications-list">
                <div 
                  v-for="notif in filteredNotifications" 
                  :key="notif.id"
                  class="notification-item"
                  :class="{ unread: !notif.is_read }"
                  @click="handleNotificationClick(notif)"
                >
                  <div class="notification-icon" :class="getNotificationClass(notif.notification_type)">
                    <el-icon :size="24">{{ getNotificationIcon(notif.notification_type) }}</el-icon>
                  </div>
                  
                  <div class="notification-content">
                    <div class="notification-header">
                      <span class="notification-title">{{ notif.title }}</span>
                      <span class="notification-time">{{ formatTime(notif.created_at) }}</span>
                    </div>
                    <div class="notification-message">{{ notif.message }}</div>
                  </div>
                  
                  <div class="notification-actions">
                    <el-button 
                      v-if="!notif.is_read" 
                      type="primary" 
                      link 
                      size="small"
                      @click.stop="markAsRead(notif.id)"
                    >
                      标记已读
                    </el-button>
                  </div>
                </div>
                
                <div v-if="filteredNotifications.length === 0" class="empty-notifications">
                  <el-empty description="暂无通知" :image-size="80" />
                </div>
              </div>
            </el-tab-pane>
            
            <el-tab-pane :label="`未读 (${unreadCount})`" name="unread">
              <div class="notifications-list">
                <div 
                  v-for="notif in unreadNotifications" 
                  :key="notif.id"
                  class="notification-item unread"
                  @click="handleNotificationClick(notif)"
                >
                  <div class="notification-icon" :class="getNotificationClass(notif.notification_type)">
                    <el-icon :size="24">{{ getNotificationIcon(notif.notification_type) }}</el-icon>
                  </div>
                  
                  <div class="notification-content">
                    <div class="notification-header">
                      <span class="notification-title">{{ notif.title }}</span>
                      <span class="notification-time">{{ formatTime(notif.created_at) }}</span>
                    </div>
                    <div class="notification-message">{{ notif.message }}</div>
                  </div>
                  
                  <div class="notification-actions">
                    <el-button 
                      type="primary" 
                      link 
                      size="small"
                      @click.stop="markAsRead(notif.id)"
                    >
                      标记已读
                    </el-button>
                  </div>
                </div>
                
                <div v-if="unreadNotifications.length === 0" class="empty-notifications">
                  <el-empty description="暂无未读通知" :image-size="80" />
                </div>
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-col>

      <el-col :span="6">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><DataAnalysis /></el-icon>
            通知统计
          </div>
          
          <div class="stats-grid">
            <div class="stat-card warning">
              <div class="stat-icon">
                <el-icon :size="28"><Warning /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.warning }}</div>
                <div class="stat-label">风险预警</div>
              </div>
            </div>
            
            <div class="stat-card info">
              <div class="stat-icon">
                <el-icon :size="28"><InfoFilled /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.info }}</div>
                <div class="stat-label">系统通知</div>
              </div>
            </div>
            
            <div class="stat-card success">
              <div class="stat-icon">
                <el-icon :size="28"><CircleCheck /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.success }}</div>
                <div class="stat-label">养护提醒</div>
              </div>
            </div>
          </div>
        </div>

        <div class="card-section" style="margin-top: 24px;">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Lightning /></el-icon>
            实时预警演示
          </div>
          
          <div class="demo-section">
            <p class="demo-desc">点击下方按钮模拟接收实时预警通知</p>
            <el-row :gutter="12">
              <el-col :span="12">
                <el-button 
                  type="danger" 
                  size="small"
                  @click="sendDemoNotification('warning')"
                  class="demo-btn"
                >
                  <el-icon><WarningFilled /></el-icon>
                  病虫害预警
                </el-button>
              </el-col>
              <el-col :span="12">
                <el-button 
                  type="warning" 
                  size="small"
                  @click="sendDemoNotification('water')"
                  class="demo-btn"
                >
                  <el-icon><WaterMelon /></el-icon>
                  浇水提醒
                </el-button>
              </el-col>
            </el-row>
          </div>
        </div>

        <div class="card-section" style="margin-top: 24px;">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><InfoFilled /></el-icon>
            通知说明
          </div>
          
          <div class="instructions">
            <div class="instruction-item">
              <div class="instruction-icon warning">
                <el-icon><Warning /></el-icon>
              </div>
              <div class="instruction-content">
                <div class="instruction-title">风险预警</div>
                <div class="instruction-desc">当植物被检测到高病虫害风险时发送</div>
              </div>
            </div>
            
            <div class="instruction-item">
              <div class="instruction-icon info">
                <el-icon><InfoFilled /></el-icon>
              </div>
              <div class="instruction-content">
                <div class="instruction-title">系统通知</div>
                <div class="instruction-desc">系统更新、维护等重要信息</div>
              </div>
            </div>
            
            <div class="instruction-item">
              <div class="instruction-icon success">
                <el-icon><CircleCheck /></el-icon>
              </div>
              <div class="instruction-content">
                <div class="instruction-title">养护提醒</div>
                <div class="instruction-desc">根据预测结果的浇水、施肥等提醒</div>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useNotificationsStore } from '@/stores/notifications'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import 'dayjs/locale/zh-cn'

dayjs.extend(relativeTime)
dayjs.locale('zh-cn')

const router = useRouter()
const notificationsStore = useNotificationsStore()

const activeTab = ref('all')
const notifications = ref([
  {
    id: 1,
    title: '病虫害预警',
    message: '检测到「社区玫瑰园」病虫害风险较高（78%），建议立即检查叶片。',
    notification_type: 'warning',
    is_read: false,
    plant_id: 1,
    created_at: new Date(Date.now() - 1000 * 60 * 15).toISOString()
  },
  {
    id: 2,
    title: '浇水提醒',
    message: '「番茄种植箱」土壤湿度偏低，预测未来3天需要浇水。',
    notification_type: 'info',
    is_read: false,
    plant_id: 2,
    created_at: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString()
  },
  {
    id: 3,
    title: '养护记录已保存',
    message: '您为「阴生蕨类」记录的浇水操作已成功保存，获得 +5 积分。',
    notification_type: 'success',
    is_read: true,
    plant_id: 3,
    created_at: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString()
  },
  {
    id: 4,
    title: '系统通知',
    message: '平台已更新至 v2.0 版本，新增图片诊断功能，快来体验吧！',
    notification_type: 'info',
    is_read: true,
    plant_id: null,
    created_at: new Date(Date.now() - 1000 * 60 * 60 * 48).toISOString()
  },
  {
    id: 5,
    title: '团队认领成功',
    message: '您成功加入「绿化先锋队」团队，获得 +10 积分！',
    notification_type: 'success',
    is_read: true,
    plant_id: null,
    created_at: new Date(Date.now() - 1000 * 60 * 60 * 72).toISOString()
  }
])

const unreadCount = computed(() => notifications.value.filter(n => !n.is_read).length)

const unreadNotifications = computed(() => notifications.value.filter(n => !n.is_read))

const filteredNotifications = computed(() => {
  if (activeTab.value === 'unread') {
    return unreadNotifications.value
  }
  return notifications.value
})

const stats = computed(() => ({
  warning: notifications.value.filter(n => n.notification_type === 'warning').length,
  info: notifications.value.filter(n => n.notification_type === 'info').length,
  success: notifications.value.filter(n => n.notification_type === 'success').length
}))

function formatTime(timeStr) {
  return dayjs(timeStr).fromNow()
}

function getNotificationClass(type) {
  const map = {
    warning: 'warning',
    error: 'danger',
    success: 'success',
    info: 'info'
  }
  return map[type] || 'info'
}

function getNotificationIcon(type) {
  const map = {
    warning: 'WarningFilled',
    error: 'CircleCloseFilled',
    success: 'CircleCheckFilled',
    info: 'InfoFilled'
  }
  return map[type] || 'BellFilled'
}

function handleNotificationClick(notif) {
  if (!notif.is_read) {
    markAsRead(notif.id)
  }
  
  if (notif.plant_id) {
    router.push(`/plants/${notif.plant_id}`)
  }
}

function markAsRead(notifId) {
  const notif = notifications.value.find(n => n.id === notifId)
  if (notif) {
    notif.is_read = true
    ElMessage.success('已标记为已读')
  }
}

function markAllRead() {
  notifications.value.forEach(n => {
    n.is_read = true
  })
  ElMessage.success('全部标记为已读')
}

function sendDemoNotification(type) {
  const newNotif = {
    id: notifications.value.length + 1,
    title: type === 'warning' ? '【实时预警】病虫害风险' : '【实时提醒】浇水需求',
    message: type === 'warning' 
      ? '实时监测显示「阴生蕨类」存在高病虫害风险，请及时检查。'
      : '「香草罗勒」土壤湿度持续下降，建议尽快浇水。',
    notification_type: type === 'warning' ? 'warning' : 'info',
    is_read: false,
    plant_id: type === 'warning' ? 3 : 4,
    created_at: new Date().toISOString()
  }
  
  notifications.value.unshift(newNotif)
  ElMessage({
    type: type === 'warning' ? 'warning' : 'info',
    message: newNotif.title,
    duration: 5000
  })
}

onMounted(() => {
  // 可以在这里调用API获取真实的通知数据
  // notificationsStore.fetchNotifications()
})
</script>

<style scoped>
.notifications-page {
  max-width: 1400px;
  margin: 0 auto;
}

.title-actions {
  margin-left: auto;
}

.notifications-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px 0;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  border-left: 3px solid transparent;
}

.notification-item:hover {
  background: #e8f5e9;
}

.notification-item.unread {
  background: #fff;
  border-left-color: #4CAF50;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.15);
}

.notification-item.unread:hover {
  background: #f0f9eb;
}

.notification-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-right: 16px;
}

.notification-icon.warning {
  background: #fef0f0;
  color: #f56c6c;
}

.notification-icon.info {
  background: #ecf5ff;
  color: #409eff;
}

.notification-icon.success {
  background: #f0f9eb;
  color: #67c23a;
}

.notification-icon.danger {
  background: #fef0f0;
  color: #f56c6c;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.notification-title {
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.notification-item.unread .notification-title {
  color: #333;
  font-weight: 700;
}

.notification-time {
  font-size: 12px;
  color: #909399;
  flex-shrink: 0;
  margin-left: 16px;
}

.notification-message {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
}

.notification-actions {
  margin-left: 16px;
  flex-shrink: 0;
}

.empty-notifications {
  padding: 60px 0;
}

.stats-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 8px;
}

.stat-card.warning {
  background: linear-gradient(135deg, #fef0f0 0%, #fde2e2 100%);
}

.stat-card.info {
  background: linear-gradient(135deg, #ecf5ff 0%, #d9ecff 100%);
}

.stat-card.success {
  background: linear-gradient(135deg, #f0f9eb 0%, #e1f3d8 100%);
}

.stat-card.warning .stat-icon { color: #f56c6c; }
.stat-card.info .stat-icon { color: #409eff; }
.stat-card.success .stat-icon { color: #67c23a; }

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #333;
}

.stat-label {
  font-size: 13px;
  color: #666;
}

.demo-section {
  padding: 8px 0;
}

.demo-desc {
  font-size: 13px;
  color: #909399;
  margin-bottom: 16px;
}

.demo-btn {
  width: 100%;
  margin-bottom: 8px;
}

.instructions {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.instruction-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.instruction-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.instruction-icon.warning {
  background: #fef0f0;
  color: #f56c6c;
}

.instruction-icon.info {
  background: #ecf5ff;
  color: #409eff;
}

.instruction-icon.success {
  background: #f0f9eb;
  color: #67c23a;
}

.instruction-content {
  flex: 1;
}

.instruction-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  font-size: 14px;
}

.instruction-desc {
  font-size: 12px;
  color: #666;
  line-height: 1.5;
}
</style>
