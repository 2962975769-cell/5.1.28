<template>
  <div id="app" class="app-container">
    <el-container>
      <el-header class="app-header">
        <div class="header-content">
          <div class="logo" @click="goHome">
            <el-icon :size="28" color="#4CAF50"><Tree /></el-icon>
            <span class="logo-text">绿植养护预警平台</span>
          </div>
          
          <el-menu 
            :default-active="activeMenu" 
            mode="horizontal" 
            background-color="transparent"
            text-color="#fff"
            active-text-color="#81C784"
            class="main-menu"
          >
            <el-menu-item index="/" @click="goHome">
              <el-icon><House /></el-icon>
              <span>首页</span>
            </el-menu-item>
            <el-menu-item index="/map" @click="goMap">
              <el-icon><MapLocation /></el-icon>
              <span>地图</span>
            </el-menu-item>
            <el-menu-item index="/heatmap" @click="goHeatmap">
              <el-icon><DataLine /></el-icon>
              <span>热力图</span>
            </el-menu-item>
            <el-menu-item index="/teams" @click="goTeams">
              <el-icon><User /></el-icon>
              <span>团队</span>
            </el-menu-item>
            <el-menu-item index="/leaderboard" @click="goLeaderboard">
              <el-icon><Trophy /></el-icon>
              <span>排行榜</span>
            </el-menu-item>
            <el-menu-item index="/diagnosis" @click="goDiagnosis">
              <el-icon><Picture /></el-icon>
              <span>图片诊断</span>
            </el-menu-item>
          </el-menu>
          
          <div class="user-section">
            <template v-if="userStore.isLoggedIn">
              <el-badge :value="notificationsStore.unreadCount" :hidden="notificationsStore.unreadCount === 0" class="notification-badge">
                <el-button type="primary" link @click="goNotifications" class="notification-btn">
                  <el-icon :size="20"><Bell /></el-icon>
                </el-button>
              </el-badge>
              
              <el-dropdown @command="handleUserCommand">
                <span class="user-info">
                  <el-avatar :size="36" class="user-avatar">
                    <el-icon><User /></el-icon>
                  </el-avatar>
                  <span class="username">{{ userStore.username }}</span>
                  <el-tag type="success" size="small" class="points-tag">
                    {{ userStore.points }} 积分
                  </el-tag>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">
                      <el-icon><User /></el-icon>个人中心
                    </el-dropdown-item>
                    <el-dropdown-item command="notifications">
                      <el-icon><Bell /></el-icon>通知中心
                    </el-dropdown-item>
                    <el-dropdown-item divided command="logout">
                      <el-icon><SwitchButton /></el-icon>退出登录
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </template>
            
            <template v-else>
              <el-button type="primary" @click="goLogin">登录</el-button>
              <el-button @click="goRegister">注册</el-button>
            </template>
          </div>
        </div>
      </el-header>
      
      <el-main class="app-main">
        <router-view />
      </el-main>
      
      <el-footer class="app-footer">
        <div class="footer-content">
          <p>&copy; 2024 绿植养护预警平台 - 让社区绿化更智能</p>
          <p>面向社区园艺爱好者与物业管理人员</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useNotificationsStore } from '@/stores/notifications'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const notificationsStore = useNotificationsStore()

const activeMenu = computed(() => route.path)

onMounted(() => {
  userStore.initialize()
})

function goHome() {
  router.push('/')
}

function goMap() {
  router.push('/map')
}

function goHeatmap() {
  router.push('/heatmap')
}

function goTeams() {
  router.push('/teams')
}

function goLeaderboard() {
  router.push('/leaderboard')
}

function goDiagnosis() {
  if (!userStore.isLoggedIn) {
    router.push({ name: 'Login', query: { redirect: '/diagnosis' } })
    return
  }
  router.push('/diagnosis')
}

function goNotifications() {
  if (!userStore.isLoggedIn) {
    router.push({ name: 'Login', query: { redirect: '/notifications' } })
    return
  }
  router.push('/notifications')
}

function goLogin() {
  router.push('/login')
}

function goRegister() {
  router.push('/register')
}

async function handleUserCommand(command) {
  switch (command) {
    case 'profile':
      router.push('/')
      break
    case 'notifications':
      router.push('/notifications')
      break
    case 'logout':
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        await userStore.logout()
        router.push('/')
      } catch {
        // 用户取消
      }
      break
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.app-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #2E7D32 0%, #4CAF50 100%);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  padding: 0;
  height: 64px !important;
  line-height: 64px;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 24px;
  max-width: 1440px;
  margin: 0 auto;
  width: 100%;
}

.logo {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.logo-text {
  color: white;
  font-size: 20px;
  font-weight: 600;
  margin-left: 10px;
}

.main-menu {
  border-bottom: none;
  background-color: transparent !important;
}

.main-menu .el-menu-item {
  border-bottom: none !important;
  height: 64px;
  line-height: 64px;
}

.main-menu .el-menu-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.user-section {
  display: flex;
  align-items: center;
  gap: 16px;
}

.notification-badge {
  margin-right: 8px;
}

.notification-btn {
  color: white;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  color: white;
}

.user-avatar {
  background-color: rgba(255, 255, 255, 0.2);
}

.username {
  margin: 0 12px;
  font-weight: 500;
}

.points-tag {
  background-color: rgba(255, 255, 255, 0.2);
  border-color: transparent;
  color: white;
}

.app-main {
  flex: 1;
  background-color: #f5f5f5;
  padding: 24px;
  overflow-y: auto;
}

.app-footer {
  background-color: #333;
  color: #999;
  text-align: center;
  padding: 20px 0;
  font-size: 14px;
}

.footer-content p {
  margin: 5px 0;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #4CAF50;
}

.card-section {
  background: white;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.risk-high {
  color: #f56c6c;
  font-weight: 600;
}

.risk-medium {
  color: #e6a23c;
  font-weight: 600;
}

.risk-low {
  color: #67c23a;
  font-weight: 600;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
}

.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  color: #909399;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 24px;
  color: white;
  text-align: center;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.stat-card.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.stat-card.orange {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-card.blue {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}
</style>
