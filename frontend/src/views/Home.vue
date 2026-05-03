<template>
  <div class="home-page">
    <div class="hero-section">
      <div class="hero-content">
        <h1>协作式城市绿植养护预警平台</h1>
        <p class="subtitle">面向社区园艺爱好者与物业管理人员的智能绿植养护解决方案</p>
        <div class="hero-features">
          <div class="feature-item">
            <el-icon :size="32" color="#4CAF50"><MapLocation /></el-icon>
            <span>地图定位上传</span>
          </div>
          <div class="feature-item">
            <el-icon :size="32" color="#4CAF50"><TrendCharts /></el-icon>
            <span>AI智能预测</span>
          </div>
          <div class="feature-item">
            <el-icon :size="32" color="#4CAF50"><ChatDotRound /></el-icon>
            <span>实时预警推送</span>
          </div>
          <div class="feature-item">
            <el-icon :size="32" color="#4CAF50"><User /></el-icon>
            <span>团队协作养护</span>
          </div>
        </div>
      </div>
    </div>

    <div class="content-section">
      <el-row :gutter="24">
        <el-col :span="24">
          <div class="page-title">
            <el-icon :size="28" color="#4CAF50"><DataAnalysis /></el-icon>
            平台统计概览
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="24" class="stats-row">
        <el-col :span="6">
          <div class="stat-card green">
            <el-icon :size="48"><Tree /></el-icon>
            <div class="stat-value">{{ stats.total_plants || 0 }}</div>
            <div class="stat-label">绿植总数</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card blue">
            <el-icon :size="48"><User /></el-icon>
            <div class="stat-value">{{ stats.total_users || 0 }}</div>
            <div class="stat-label">注册用户</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <el-icon :size="48"><OfficeBuilding /></el-icon>
            <div class="stat-value">{{ stats.total_teams || 0 }}</div>
            <div class="stat-label">养护团队</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card orange">
            <el-icon :size="48"><Warning /></el-icon>
            <div class="stat-value">{{ stats.high_risk_predictions || 0 }}</div>
            <div class="stat-label">高风险预警</div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="24" class="content-row">
        <el-col :span="12">
          <div class="card-section">
            <div class="section-title">
              <el-icon :size="22" color="#4CAF50"><TrendCharts /></el-icon>
              近期养护活动
            </div>
            
            <div v-if="recentPlants.length > 0" class="plant-list">
              <div 
                v-for="plant in recentPlants" 
                :key="plant.id" 
                class="plant-item"
                @click="viewPlant(plant.id)"
              >
                <el-avatar :size="48" class="plant-avatar">
                  <img v-if="plant.image_path" :src="plant.image_path" :alt="plant.name" />
                  <el-icon v-else><Tree /></el-icon>
                </el-avatar>
                <div class="plant-info">
                  <div class="plant-name">{{ plant.name }}</div>
                  <div class="plant-species">{{ plant.species }} · {{ plant.location_type === 'public' ? '公区' : '私人' }}</div>
                </div>
                <div class="plant-meta">
                  <el-tag :type="plant.is_public ? 'success' : 'info'" size="small">
                    {{ plant.is_public ? '公区' : '私人' }}
                  </el-tag>
                </div>
              </div>
            </div>
            
            <div v-else class="empty-container">
              <el-empty description="暂无绿植数据" />
            </div>
          </div>
        </el-col>

        <el-col :span="12">
          <div class="card-section">
            <div class="section-title">
              <el-icon :size="22" color="#4CAF50"><Trophy /></el-icon>
              积分排行榜 TOP 5
            </div>
            
            <div v-if="stats.top_users && stats.top_users.length > 0" class="leaderboard-list">
              <div 
                v-for="(user, index) in stats.top_users" 
                :key="index" 
                class="leaderboard-item"
              >
                <div class="rank-badge" :class="`rank-${index + 1}`">
                  {{ index + 1 }}
                </div>
                <el-avatar :size="36" class="user-avatar-mini">
                  <el-icon><User /></el-icon>
                </el-avatar>
                <div class="user-info">
                  <div class="username">{{ user.username }}</div>
                </div>
                <div class="user-points">
                  <el-tag type="warning" size="large">
                    {{ user.points }} 积分
                  </el-tag>
                </div>
              </div>
            </div>
            
            <div v-else class="empty-container">
              <el-empty description="暂无排行数据" />
            </div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="24">
        <el-col :span="24">
          <div class="card-section quick-actions">
            <div class="section-title">
              <el-icon :size="22" color="#4CAF50"><Operation /></el-icon>
              快捷操作
            </div>
            <el-row :gutter="16">
              <el-col :span="6">
                <el-button type="primary" size="large" @click="goToMap" class="action-btn">
                  <el-icon><MapLocation /></el-icon>
                  查看地图
                </el-button>
              </el-col>
              <el-col :span="6">
                <el-button type="success" size="large" @click="goToAddPlant" class="action-btn">
                  <el-icon><Plus /></el-icon>
                  添加绿植
                </el-button>
              </el-col>
              <el-col :span="6">
                <el-button type="warning" size="large" @click="goToHeatmap" class="action-btn">
                  <el-icon><DataLine /></el-icon>
                  查看热力图
                </el-button>
              </el-col>
              <el-col :span="6">
                <el-button type="info" size="large" @click="goToDiagnosis" class="action-btn">
                  <el-icon><Picture /></el-icon>
                  图片诊断
                </el-button>
              </el-col>
            </el-row>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/utils/api'
import { ElMessage } from 'element-plus'

const router = useRouter()

const stats = ref({})
const recentPlants = ref([])
const loading = ref(false)

async function fetchStats() {
  try {
    const response = await api.get('/api/stats')
    stats.value = response.data
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

async function fetchRecentPlants() {
  try {
    const response = await api.get('/api/plants')
    recentPlants.value = response.data.slice(0, 5)
  } catch (error) {
    console.error('Failed to fetch plants:', error)
  }
}

function viewPlant(plantId) {
  router.push(`/plants/${plantId}`)
}

function goToMap() {
  router.push('/map')
}

function goToAddPlant() {
  router.push('/plants/add')
}

function goToHeatmap() {
  router.push('/heatmap')
}

function goToDiagnosis() {
  router.push('/diagnosis')
}

onMounted(() => {
  fetchStats()
  fetchRecentPlants()
})
</script>

<style scoped>
.home-page {
  min-height: 100%;
}

.hero-section {
  background: linear-gradient(135deg, #1a472a 0%, #2d5a27 50%, #3c6e34 100%);
  padding: 60px 24px;
  margin: -24px -24px 24px -24px;
  position: relative;
  overflow: hidden;
}

.hero-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}

.hero-content {
  position: relative;
  z-index: 1;
  text-align: center;
  color: white;
  max-width: 900px;
  margin: 0 auto;
}

.hero-content h1 {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 16px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin-bottom: 40px;
}

.hero-features {
  display: flex;
  justify-content: center;
  gap: 48px;
  flex-wrap: wrap;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  transition: transform 0.3s ease, background 0.3s ease;
}

.feature-item:hover {
  transform: translateY(-4px);
  background: rgba(255, 255, 255, 0.15);
}

.feature-item span {
  font-size: 16px;
  font-weight: 500;
}

.stats-row {
  margin-bottom: 24px;
}

.content-row {
  margin-bottom: 24px;
}

.plant-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.plant-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #f9f9f9;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s ease, transform 0.2s ease;
}

.plant-item:hover {
  background: #e8f5e9;
  transform: translateX(4px);
}

.plant-avatar {
  background-color: #c8e6c9;
  margin-right: 16px;
}

.plant-info {
  flex: 1;
}

.plant-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.plant-species {
  font-size: 13px;
  color: #666;
}

.leaderboard-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.leaderboard-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #f9f9f9;
  border-radius: 8px;
}

.rank-badge {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
  margin-right: 12px;
  background: #909399;
  color: white;
}

.rank-1 {
  background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
}

.rank-2 {
  background: linear-gradient(135deg, #c0c0c0 0%, #a9a9a9 100%);
}

.rank-3 {
  background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%);
}

.user-avatar-mini {
  background-color: #e0e0e0;
  margin-right: 12px;
}

.user-info {
  flex: 1;
}

.username {
  font-weight: 600;
  color: #333;
}

.user-points {
  margin-left: auto;
}

.quick-actions {
  text-align: center;
}

.action-btn {
  width: 100%;
  height: 56px;
  font-size: 16px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
</style>
