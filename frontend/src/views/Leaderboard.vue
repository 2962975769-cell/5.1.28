<template>
  <div class="leaderboard-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><Trophy /></el-icon>
      积分排行榜
    </div>

    <el-row :gutter="24">
      <el-col :span="24">
        <div class="card-section podium-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Medal /></el-icon>
            TOP 3 园艺达人
          </div>
          
          <div class="podium-container" v-if="topUsers.length >= 3">
            <div class="podium-item second" @click="viewUser(topUsers[1])">
              <div class="podium-avatar">
                <el-avatar :size="72">
                  <el-icon :size="40"><User /></el-icon>
                </el-avatar>
              </div>
              <div class="podium-name">{{ topUsers[1].username }}</div>
              <div class="podium-points">
                <el-icon color="#c0c0c0"><Coin /></el-icon>
                <span>{{ topUsers[1].points }}</span>
              </div>
              <div class="podium-rank second-rank">
                <span>2</span>
              </div>
            </div>

            <div class="podium-item first" @click="viewUser(topUsers[0])">
              <div class="crown">
                <el-icon :size="36" color="#ffd700"><FirstAidKit /></el-icon>
              </div>
              <div class="podium-avatar">
                <el-avatar :size="96">
                  <el-icon :size="52"><User /></el-icon>
                </el-avatar>
              </div>
              <div class="podium-name">{{ topUsers[0].username }}</div>
              <div class="podium-points">
                <el-icon color="#ffd700"><Coin /></el-icon>
                <span>{{ topUsers[0].points }}</span>
              </div>
              <div class="podium-rank first-rank">
                <span>1</span>
              </div>
            </div>

            <div class="podium-item third" @click="viewUser(topUsers[2])">
              <div class="podium-avatar">
                <el-avatar :size="64">
                  <el-icon :size="36"><User /></el-icon>
                </el-avatar>
              </div>
              <div class="podium-name">{{ topUsers[2].username }}</div>
              <div class="podium-points">
                <el-icon color="#cd7f32"><Coin /></el-icon>
                <span>{{ topUsers[2].points }}</span>
              </div>
              <div class="podium-rank third-rank">
                <span>3</span>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top: 24px;">
      <el-col :span="16">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><List /></el-icon>
            完整排行榜
          </div>
          
          <div v-if="leaderboard.length > 0" class="leaderboard-table">
            <el-table 
              :data="leaderboard" 
              style="width: 100%"
              :stripe="true"
            >
              <el-table-column prop="rank" label="排名" width="100" align="center">
                <template #default="scope">
                  <div class="rank-cell">
                    <span v-if="scope.row.rank === 1" class="rank-badge gold">
                      <el-icon><Trophy /></el-icon>
                    </span>
                    <span v-else-if="scope.row.rank === 2" class="rank-badge silver">
                      <el-icon><Medal /></el-icon>
                    </span>
                    <span v-else-if="scope.row.rank === 3" class="rank-badge bronze">
                      <el-icon><Award /></el-icon>
                    </span>
                    <span v-else class="rank-number">{{ scope.row.rank }}</span>
                  </div>
                </template>
              </el-table-column>

              <el-table-column prop="username" label="用户" min-width="200">
                <template #default="scope">
                  <div class="user-cell">
                    <el-avatar :size="40" class="user-avatar">
                      <el-icon><User /></el-icon>
                    </el-avatar>
                    <div class="user-info">
                      <div class="user-name">{{ scope.row.username }}</div>
                      <el-tag size="small" :type="getRoleType(scope.row.role)">
                        {{ getRoleText(scope.row.role) }}
                      </el-tag>
                    </div>
                  </div>
                </template>
              </el-table-column>

              <el-table-column prop="points" label="积分" width="150" align="center">
                <template #default="scope">
                  <div class="points-cell">
                    <span class="points-value">{{ scope.row.points }}</span>
                    <span class="points-label">积分</span>
                  </div>
                </template>
              </el-table-column>

              <el-table-column label="操作" width="120" align="center">
                <template #default="scope">
                  <el-button type="primary" link size="small" @click="viewUser(scope.row)">
                    查看详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
          
          <div v-else class="empty-container">
            <el-empty description="暂无排行榜数据" />
          </div>
        </div>
      </el-col>

      <el-col :span="8">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><InfoFilled /></el-icon>
            积分规则
          </div>
          
          <div class="rules-list">
            <div class="rule-item">
              <div class="rule-icon add">
                <el-icon><Plus /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">添加绿植</div>
                <div class="rule-points">+10 积分</div>
              </div>
            </div>
            
            <div class="rule-item">
              <div class="rule-icon water">
                <el-icon><WaterMelon /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">浇水/施肥/修剪</div>
                <div class="rule-points">+5 积分/次</div>
              </div>
            </div>
            
            <div class="rule-item">
              <div class="rule-icon claim">
                <el-icon><User /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">认领公区绿植</div>
                <div class="rule-points">+15 积分</div>
              </div>
            </div>
            
            <div class="rule-item">
              <div class="rule-icon create">
                <el-icon><OfficeBuilding /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">创建团队</div>
                <div class="rule-points">+25 积分</div>
              </div>
            </div>
            
            <div class="rule-item">
              <div class="rule-icon join">
                <el-icon"><Connection /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">加入团队</div>
                <div class="rule-points">+10 积分</div>
              </div>
            </div>
            
            <div class="rule-item">
              <div class="rule-icon diagnose">
                <el-icon><Picture /></el-icon>
              </div>
              <div class="rule-content">
                <div class="rule-title">图片诊断</div>
                <div class="rule-points">+8 积分</div>
              </div>
            </div>
          </div>
        </div>

        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Lightning /></el-icon>
            近期积分动态
          </div>
          
          <div class="recent-activities">
            <div class="activity-item">
              <div class="activity-time">今天 14:32</div>
              <div class="activity-content">
                张三 为「玫瑰花园」浇水，获得 +5 积分
              </div>
            </div>
            <div class="activity-item">
              <div class="activity-time">今天 10:15</div>
              <div class="activity-content">
                李四 创建了「绿化先锋队」团队，获得 +25 积分
              </div>
            </div>
            <div class="activity-item">
              <div class="activity-time">昨天 18:45</div>
              <div class="activity-content">
                王五 认领了「社区番茄园」，获得 +15 积分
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
import api from '@/utils/api'
import { ElMessage } from 'element-plus'

const leaderboard = ref([])
const loading = ref(false)

const topUsers = computed(() => leaderboard.value.slice(0, 3))

async function fetchLeaderboard() {
  loading.value = true
  try {
    const response = await api.get('/api/leaderboard')
    leaderboard.value = response.data
  } catch (error) {
    console.error('Failed to fetch leaderboard:', error)
    ElMessage.error('获取排行榜数据失败')
  } finally {
    loading.value = false
  }
}

function getRoleType(role) {
  if (role === 'admin') return 'danger'
  if (role === 'property') return 'warning'
  return 'info'
}

function getRoleText(role) {
  if (role === 'admin') return '管理员'
  if (role === 'property') return '物业'
  return '园艺爱好者'
}

function viewUser(user) {
  ElMessage.info(`用户 ${user.username} 详情功能开发中`)
}

onMounted(() => {
  fetchLeaderboard()
})
</script>

<style scoped>
.leaderboard-page {
  max-width: 1400px;
  margin: 0 auto;
}

.podium-section {
  padding: 32px;
}

.podium-container {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 24px;
  margin-top: 40px;
  padding-bottom: 20px;
}

.podium-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.podium-item:hover {
  transform: translateY(-8px);
}

.podium-item.first {
  order: 2;
}

.podium-item.second {
  order: 1;
}

.podium-item.third {
  order: 3;
}

.crown {
  position: absolute;
  top: -30px;
  animation: float 2s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.podium-avatar {
  margin-bottom: 12px;
  position: relative;
}

.podium-item.first .podium-avatar {
  margin-bottom: 16px;
}

:deep(.el-avatar) {
  background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
}

.podium-name {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.podium-points {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 16px;
}

.podium-item.first .podium-name {
  font-size: 22px;
}

.podium-item.first .podium-points {
  font-size: 24px;
}

.podium-rank {
  width: 80px;
  height: 80px;
  border-radius: 50% 50% 0 0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: auto;
}

.podium-rank span {
  font-size: 32px;
  font-weight: 700;
  color: white;
  margin-top: -10px;
}

.first-rank {
  background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
  height: 100px;
}

.second-rank {
  background: linear-gradient(135deg, #c0c0c0 0%, #a9a9a9 100%);
  height: 70px;
}

.third-rank {
  background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%);
  height: 50px;
}

.rank-cell {
  display: flex;
  align-items: center;
  justify-content: center;
}

.rank-badge {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
}

.rank-badge.gold {
  background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
  color: white;
}

.rank-badge.silver {
  background: linear-gradient(135deg, #c0c0c0 0%, #a9a9a9 100%);
  color: white;
}

.rank-badge.bronze {
  background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%);
  color: white;
}

.rank-number {
  font-size: 18px;
  font-weight: 600;
  color: #909399;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  background: #e0e0e0;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-name {
  font-weight: 600;
  color: #333;
}

.points-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.points-value {
  font-size: 20px;
  font-weight: 700;
  color: #4CAF50;
}

.points-label {
  font-size: 12px;
  color: #909399;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.rule-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background 0.2s ease;
}

.rule-item:hover {
  background: #e8f5e9;
}

.rule-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.rule-icon.add { background: #e3f2fd; color: #1976d2; }
.rule-icon.water { background: #e0f7fa; color: #0097a7; }
.rule-icon.claim { background: #fff3e0; color: #f57c00; }
.rule-icon.create { background: #f3e5f5; color: #7b1fa2; }
.rule-icon.join { background: #e8f5e9; color: #388e3c; }
.rule-icon.diagnose { background: #fce4ec; color: #c2185b; }

.rule-content {
  flex: 1;
}

.rule-title {
  font-weight: 500;
  color: #333;
  margin-bottom: 2px;
}

.rule-points {
  font-size: 13px;
  color: #4CAF50;
  font-weight: 600;
}

.recent-activities {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 3px solid #4CAF50;
}

.activity-time {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.activity-content {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}
</style>
