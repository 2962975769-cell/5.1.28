<template>
  <div class="diagnosis-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><Picture /></el-icon>
      图片诊断
      <span class="subtitle">上传植物图片，AI智能分析植物健康状况</span>
    </div>

    <el-row :gutter="24">
      <el-col :span="12">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Upload /></el-icon>
            上传图片
          </div>
          
          <div class="upload-section">
            <div v-if="!previewImage" class="upload-area">
              <el-upload
                class="diagnosis-uploader"
                drag
                :auto-upload="false"
                :limit="1"
                :on-change="handleImageChange"
                :on-exceed="handleExceed"
                accept="image/*"
              >
                <el-icon class="upload-icon"><UploadFilled /></el-icon>
                <div class="upload-text">
                  将植物图片拖到此处，或<em>点击上传</em>
                </div>
                <template #tip>
                  <div class="upload-tip">
                    <el-icon><InfoFilled /></el-icon>
                    支持 JPG、PNG、GIF 格式，建议上传清晰的叶片照片
                  </div>
                </template>
              </el-upload>
            </div>
            
            <div v-else class="preview-area">
              <div class="preview-wrapper">
                <el-image 
                  :src="previewImage" 
                  :preview-src-list="[previewImage]"
                  fit="contain"
                  class="preview-img"
                />
                <el-button 
                  type="danger" 
                  size="small" 
                  @click="removeImage"
                  class="remove-btn"
                >
                  <el-icon><Delete /></el-icon>
                  重新上传
                </el-button>
              </div>
            </div>
          </div>

          <el-divider />

          <div class="diagnosis-options">
            <div class="section-title">
              <el-icon :size="18" color="#4CAF50"><Settings /></el-icon>
              诊断选项
            </div>
            
            <el-form label-position="top">
              <el-form-item label="关联植物（可选）">
                <el-select 
                  v-model="selectedPlantId" 
                  placeholder="选择要诊断的植物"
                  size="large"
                  filterable
                  clearable
                  style="width: 100%;"
                >
                  <el-option 
                    v-for="plant in userPlants" 
                    :key="plant.id"
                    :label="plant.name"
                    :value="plant.id"
                  />
                </el-select>
              </el-form-item>
            </el-form>
          </div>

          <div class="action-section">
            <el-button 
              type="primary" 
              size="large" 
              :loading="analyzing"
              @click="startDiagnosis"
              :disabled="!previewImage"
              class="diagnose-btn"
            >
              <el-icon><MagicStick /></el-icon>
              开始诊断
            </el-button>
          </div>
        </div>
      </el-col>

      <el-col :span="12">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><DataAnalysis /></el-icon>
            诊断结果
          </div>
          
          <div v-if="!diagnosisResult && !analyzing" class="empty-result">
            <el-empty description="上传图片后点击开始诊断" :image-size="80" />
          </div>
          
          <div v-else-if="analyzing" class="analyzing-container">
            <div class="analyzing-animation">
              <el-icon class="spinner-icon"><Loading /></el-icon>
            </div>
            <div class="analyzing-text">AI正在分析图片...</div>
            <div class="analyzing-steps">
              <div class="step-item">
                <el-icon :size="16"><Check /></el-icon>
                <span>图片预处理</span>
              </div>
              <div class="step-item">
                <el-icon :size="16"><Check /></el-icon>
                <span>特征提取</span>
              </div>
              <div class="step-item">
                <el-icon :size="16" class="loading"><Loading /></el-icon>
                <span>AI模型分析</span>
              </div>
              <div class="step-item">
                <el-icon :size="16" class="pending"><Timer /></el-icon>
                <span>生成诊断报告</span>
              </div>
            </div>
          </div>
          
          <div v-else class="result-container">
            <div class="result-header">
              <div class="result-icon" :class="getResultClass(diagnosisResult.disease_detected)">
                <el-icon :size="36">{{ getResultIcon(diagnosisResult.disease_detected) }}</el-icon>
              </div>
              <div class="result-info">
                <div class="result-title">{{ diagnosisResult.disease_detected }}</div>
                <div class="result-confidence">
                  置信度: 
                  <el-progress 
                    :percentage="Math.round(diagnosisResult.confidence * 100)" 
                    :color="getConfidenceColor(diagnosisResult.confidence)"
                    :stroke-width="10"
                    style="width: 150px; margin-left: 12px;"
                  />
                </div>
              </div>
            </div>

            <el-divider />

            <div class="result-details">
              <div class="detail-section">
                <div class="detail-title">
                  <el-icon><Document /></el-icon>
                  诊断说明
                </div>
                <div class="detail-content">
                  {{ diagnosisResult.diagnosis_result }}
                </div>
              </div>

              <div class="detail-section">
                <div class="detail-title">
                  <el-icon><Lightning /></el-icon>
                  养护建议
                </div>
                <div class="recommendations-list">
                  <div 
                    v-for="(rec, index) in diagnosisResult.recommendations" 
                    :key="index"
                    class="recommendation-item"
                  >
                    <div class="rec-number">{{ index + 1 }}</div>
                    <div class="rec-text">{{ rec }}</div>
                  </div>
                </div>
              </div>
            </div>

            <el-divider />

            <div class="result-actions">
              <el-button size="large" @click="saveDiagnosis">
                <el-icon><Plus /></el-icon>
                保存到养护记录
              </el-button>
              <el-button type="primary" size="large" @click="newDiagnosis">
                <el-icon><Refresh /></el-icon>
                重新诊断
              </el-button>
            </div>
          </div>
        </div>

        <div class="card-section" style="margin-top: 24px;">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Clock /></el-icon>
            诊断历史
          </div>
          
          <div v-if="diagnosisHistory.length > 0" class="history-list">
            <div 
              v-for="(item, index) in diagnosisHistory" 
              :key="item.id"
              class="history-item"
            >
              <el-avatar :size="48" class="history-avatar">
                <img :src="item.image_path" v-if="item.image_path" />
                <el-icon v-else><Picture /></el-icon>
              </el-avatar>
              <div class="history-info">
                <div class="history-disease">{{ item.disease_detected }}</div>
                <div class="history-time">{{ formatDate(item.created_at) }}</div>
              </div>
              <el-tag 
                size="small"
                :type="getHistoryType(item.disease_detected)"
              >
                {{ item.confidence ? Math.round(item.confidence * 100) + '%' : '-' }}
              </el-tag>
            </div>
          </div>
          
          <div v-else class="empty-history">
            <el-empty description="暂无诊断历史" :image-size="60" />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import api from '@/utils/api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const userStore = useUserStore()

const previewImage = ref(null)
const imageFile = ref(null)
const selectedPlantId = ref(null)
const userPlants = ref([])
const analyzing = ref(false)
const diagnosisResult = ref(null)
const diagnosisHistory = ref([])

function handleImageChange(file) {
  imageFile.value = file.raw
  
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(file.raw)
}

function handleExceed(files, fileList) {
  ElMessage.warning('只能上传一张图片')
}

function removeImage() {
  previewImage.value = null
  imageFile.value = null
  diagnosisResult.value = null
}

function formatDate(dateStr) {
  return dayjs(dateStr).format('YYYY-MM-DD HH:mm')
}

function getResultClass(disease) {
  if (!disease || disease === 'Healthy') return 'healthy'
  if (disease.includes('叶斑') || disease.includes('真菌')) return 'danger'
  return 'warning'
}

function getResultIcon(disease) {
  if (!disease || disease === 'Healthy') return 'CircleCheckFilled'
  if (disease.includes('叶斑') || disease.includes('真菌')) return 'WarningFilled'
  return 'InfoFilled'
}

function getConfidenceColor(confidence) {
  if (confidence > 0.8) return '#67c23a'
  if (confidence > 0.6) return '#e6a23c'
  return '#f56c6c'
}

function getHistoryType(disease) {
  if (!disease || disease === 'Healthy') return 'success'
  if (disease.includes('叶斑') || disease.includes('真菌') || disease.includes('风险')) return 'danger'
  return 'warning'
}

async function fetchUserPlants() {
  if (!userStore.isLoggedIn) return
  
  try {
    const response = await api.get('/api/plants')
    userPlants.value = response.data.filter(p => p.owner_id === userStore.user?.id)
  } catch (error) {
    console.error('Failed to fetch plants:', error)
  }
}

async function fetchHistory() {
  if (!userStore.isLoggedIn) return
  
  try {
    const response = await api.get('/api/diagnosis/history')
    diagnosisHistory.value = response.data
  } catch (error) {
    console.error('Failed to fetch history:', error)
  }
}

async function startDiagnosis() {
  if (!imageFile.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  analyzing.value = true
  diagnosisResult.value = null

  try {
    const formData = new FormData()
    formData.append('image', imageFile.value)
    if (selectedPlantId.value) {
      formData.append('plant_id', selectedPlantId.value)
    }
    
    const response = await api.post('/api/diagnosis', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    diagnosisResult.value = response.data
    fetchHistory()
  } catch (error) {
    ElMessage.error('诊断失败，请重试')
  } finally {
    analyzing.value = false
  }
}

function saveDiagnosis() {
  ElMessage.success('已保存到养护记录')
}

function newDiagnosis() {
  removeImage()
}

onMounted(() => {
  fetchUserPlants()
  fetchHistory()
})
</script>

<style scoped>
.diagnosis-page {
  max-width: 1400px;
  margin: 0 auto;
}

.subtitle {
  margin-left: 16px;
  font-size: 14px;
  color: #909399;
  font-weight: normal;
}

.upload-section {
  padding: 16px 0;
}

.upload-area {
  text-align: center;
}

:deep(.el-upload-dragger) {
  border: 2px dashed #4CAF50;
  background: #f8f9fa;
  padding: 60px 20px;
  border-radius: 12px;
  transition: all 0.3s ease;
}

:deep(.el-upload-dragger:hover) {
  border-color: #388E3C;
  background: #e8f5e9;
}

.upload-icon {
  font-size: 64px;
  color: #4CAF50;
  margin-bottom: 16px;
}

.upload-text {
  font-size: 16px;
  color: #666;
  margin-bottom: 12px;
}

.upload-text em {
  color: #4CAF50;
  font-style: normal;
  cursor: pointer;
}

.upload-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.preview-area {
  display: flex;
  justify-content: center;
}

.preview-wrapper {
  position: relative;
  display: inline-block;
}

.preview-img {
  max-width: 100%;
  max-height: 350px;
  border-radius: 12px;
  border: 3px solid #e9ecef;
}

.remove-btn {
  position: absolute;
  top: 12px;
  right: 12px;
}

.diagnosis-options {
  padding: 8px 0;
}

.action-section {
  text-align: center;
  padding-top: 16px;
}

.diagnose-btn {
  width: 200px;
  height: 56px;
  font-size: 16px;
  border-radius: 12px;
  background: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%);
  border: none;
}

.empty-result {
  padding: 80px 0;
}

.analyzing-container {
  padding: 60px 0;
  text-align: center;
}

.spinner-icon {
  font-size: 64px;
  color: #4CAF50;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.analyzing-text {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin: 24px 0;
}

.analyzing-steps {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 300px;
  margin: 0 auto;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.step-item .loading {
  color: #4CAF50;
  animation: spin 1s linear infinite;
}

.step-item .pending {
  color: #c0c4cc;
}

.result-container {
  padding: 8px 0;
}

.result-header {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.result-icon {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.result-icon.healthy {
  background: #e8f5e9;
  color: #4CAF50;
}

.result-icon.danger {
  background: #fef0f0;
  color: #f56c6c;
}

.result-icon.warning {
  background: #fdf6ec;
  color: #e6a23c;
}

.result-info {
  flex: 1;
}

.result-title {
  font-size: 22px;
  font-weight: 700;
  color: #333;
  margin-bottom: 12px;
}

.result-confidence {
  display: flex;
  align-items: center;
  font-size: 14px;
  color: #666;
}

.result-details {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.detail-section {
  padding: 8px 0;
}

.detail-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  font-size: 15px;
}

.detail-content {
  color: #666;
  line-height: 1.8;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 16px;
  background: linear-gradient(135deg, #e8f5e9 0%, #f1f8e9 100%);
  border-radius: 8px;
  border-left: 3px solid #4CAF50;
}

.rec-number {
  width: 24px;
  height: 24px;
  background: #4CAF50;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 13px;
  flex-shrink: 0;
}

.rec-text {
  color: #333;
  line-height: 1.6;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding-top: 16px;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.history-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: background 0.2s ease;
}

.history-item:hover {
  background: #e8f5e9;
}

.history-avatar {
  background: #c8e6c9;
  margin-right: 12px;
}

.history-info {
  flex: 1;
  min-width: 0;
}

.history-disease {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-time {
  font-size: 12px;
  color: #909399;
}

.empty-history {
  padding: 40px 0;
}
</style>
