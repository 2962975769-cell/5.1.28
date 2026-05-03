<template>
  <div class="teams-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><User /></el-icon>
      团队管理
      <el-button type="primary" class="add-btn" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        创建团队
      </el-button>
    </div>

    <el-row :gutter="24">
      <el-col :span="16">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><OfficeBuilding /></el-icon>
            团队列表
          </div>
          
          <div v-if="teams.length > 0" class="teams-grid">
            <div 
              v-for="team in teams" 
              :key="team.id" 
              class="team-card"
            >
              <div class="team-header">
                <div class="team-avatar">
                  <el-icon :size="32" color="#4CAF50"><User /></el-icon>
                </div>
                <div class="team-info">
                  <div class="team-name">{{ team.name }}</div>
                  <div class="team-description">{{ team.description || '暂无描述' }}</div>
                </div>
              </div>
              
              <div class="team-stats">
                <div class="stat-item">
                  <el-icon><User /></el-icon>
                  <span>{{ team.member_count }} 成员</span>
                </div>
                <div class="stat-item">
                  <el-icon><Calendar /></el-icon>
                  <span>创建于 {{ formatDate(team.created_at) }}</span>
                </div>
              </div>
              
              <div class="team-actions">
                <el-button 
                  type="primary" 
                  size="small"
                  @click="joinTeam(team.id)"
                  :disabled="isMemberOf(team.id)"
                >
                  {{ isMemberOf(team.id) ? '已加入' : '加入团队' }}
                </el-button>
                <el-button 
                  type="success" 
                  size="small"
                  @click="viewTeamClaims(team.id)"
                >
                  认领的绿植
                </el-button>
              </div>
            </div>
          </div>
          
          <div v-else class="empty-container">
            <el-empty description="暂无团队，快来创建第一个团队吧！" />
          </div>
        </div>
      </el-col>

      <el-col :span="8">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Star /></el-icon>
            我的团队
          </div>
          
          <div v-if="myTeams.length > 0" class="my-teams-list">
            <div 
              v-for="team in myTeams" 
              :key="team.id" 
              class="my-team-item"
            >
              <el-avatar :size="40" class="team-avatar-mini">
                <el-icon><User /></el-icon>
              </el-avatar>
              <div class="team-info-mini">
                <div class="team-name-mini">{{ team.name }}</div>
                <el-tag size="small" :type="team.role === 'leader' ? 'success' : 'info'">
                  {{ team.role === 'leader' ? '队长' : '成员' }}
                </el-tag>
              </div>
            </div>
          </div>
          
          <div v-else class="empty-container">
            <el-empty description="您还没有加入任何团队" :image-size="60" />
          </div>
        </div>

        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><InfoFilled /></el-icon>
            团队养护说明
          </div>
          
          <div class="instructions">
            <div class="instruction-item">
              <div class="instruction-number">1</div>
              <div class="instruction-content">
                <div class="instruction-title">创建或加入团队</div>
                <div class="instruction-desc">您可以创建自己的团队，或加入现有团队</div>
              </div>
            </div>
            <div class="instruction-item">
              <div class="instruction-number">2</div>
              <div class="instruction-content">
                <div class="instruction-title">认领公区绿植</div>
                <div class="instruction-desc">团队成员可以以团队名义认领公共区域的绿植</div>
              </div>
            </div>
            <div class="instruction-item">
              <div class="instruction-number">3</div>
              <div class="instruction-content">
                <div class="instruction-title">协作养护</div>
                <div class="instruction-desc">团队成员共同负责认领绿植的养护工作</div>
              </div>
            </div>
            <div class="instruction-item">
              <div class="instruction-number">4</div>
              <div class="instruction-content">
                <div class="instruction-title">获得积分奖励</div>
                <div class="instruction-desc">每次养护操作都能获得积分，提升团队排名</div>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-dialog v-model="createDialogVisible" title="创建新团队" width="500px">
      <el-form 
        ref="createFormRef"
        :model="createForm" 
        :rules="createRules" 
        label-position="top"
      >
        <el-form-item label="团队名称" prop="name">
          <el-input 
            v-model="createForm.name" 
            placeholder="请输入团队名称"
            size="large"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="团队描述" prop="description">
          <el-input 
            v-model="createForm.description" 
            type="textarea"
            :rows="3"
            placeholder="请描述团队的目标和特点..."
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createTeam">创建团队</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import api from '@/utils/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()
const userStore = useUserStore()

const teams = ref([])
const loading = ref(false)
const creating = ref(false)

const createDialogVisible = ref(false)
const createFormRef = ref(null)

const createForm = reactive({
  name: '',
  description: ''
})

const createRules = {
  name: [
    { required: true, message: '请输入团队名称', trigger: 'blur' },
    { min: 2, max: 50, message: '名称长度在 2 到 50 个字符', trigger: 'blur' }
  ]
}

const myTeams = computed(() => {
  return []
})

const userTeamIds = ref([])

function isMemberOf(teamId) {
  return userTeamIds.value.includes(teamId)
}

function formatDate(dateStr) {
  return dayjs(dateStr).format('YYYY-MM-DD')
}

async function fetchTeams() {
  loading.value = true
  try {
    const response = await api.get('/api/teams')
    teams.value = response.data
  } catch (error) {
    console.error('Failed to fetch teams:', error)
    ElMessage.error('获取团队列表失败')
  } finally {
    loading.value = false
  }
}

function showCreateDialog() {
  createForm.name = ''
  createForm.description = ''
  createDialogVisible.value = true
}

async function createTeam() {
  const valid = await createFormRef.value.validate().catch(() => false)
  if (!valid) return

  creating.value = true
  try {
    const response = await api.post('/api/teams', createForm)
    ElMessage.success('团队创建成功！')
    createDialogVisible.value = false
    fetchTeams()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '创建失败')
  } finally {
    creating.value = false
  }
}

async function joinTeam(teamId) {
  try {
    await ElMessageBox.confirm(
      '确定要加入这个团队吗？',
      '确认加入',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'info' }
    )
    
    await api.post(`/api/teams/${teamId}/join`)
    ElMessage.success('成功加入团队！')
    userTeamIds.value.push(teamId)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '加入失败')
    }
  }
}

function viewTeamClaims(teamId) {
  ElMessage.info('该功能正在开发中')
}

onMounted(() => {
  fetchTeams()
})
</script>

<style scoped>
.teams-page {
  max-width: 1400px;
  margin: 0 auto;
}

.add-btn {
  margin-left: auto;
}

.teams-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.team-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e9ecef;
  transition: all 0.3s ease;
}

.team-card:hover {
  border-color: #4CAF50;
  box-shadow: 0 4px 20px rgba(76, 175, 80, 0.15);
}

.team-header {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 16px;
}

.team-avatar {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.team-info {
  flex: 1;
  min-width: 0;
}

.team-name {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.team-description {
  font-size: 13px;
  color: #909399;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.team-stats {
  display: flex;
  gap: 20px;
  padding: 12px 0;
  border-top: 1px solid #f0f0f0;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 16px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.team-actions {
  display: flex;
  gap: 12px;
}

.team-actions .el-button {
  flex: 1;
}

.my-teams-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.my-team-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background 0.2s ease;
}

.my-team-item:hover {
  background: #e8f5e9;
}

.team-avatar-mini {
  background: #c8e6c9;
  margin-right: 12px;
}

.team-info-mini {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.team-name-mini {
  font-weight: 600;
  color: #333;
}

.instructions {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.instruction-item {
  display: flex;
  gap: 12px;
}

.instruction-number {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
  flex-shrink: 0;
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
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}
</style>
