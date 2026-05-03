<template>
  <div class="plant-detail-page" v-loading="loading">
    <div class="page-header">
      <el-button @click="goBack" type="primary" link>
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h1 class="plant-name">{{ plant?.name }}</h1>
      <div class="plant-tags" v-if="plant">
        <el-tag :type="plant.is_public ? 'success' : 'info'">
          {{ plant.is_public ? '公区绿植' : '私人绿植' }}
        </el-tag>
        <el-tag :type="getRiskType(plant.risk_level)" v-if="plant.risk_level">
          {{ getRiskText(plant.risk_level) }}
        </el-tag>
      </div>
    </div>

    <el-row :gutter="24" v-if="plant">
      <el-col :span="8">
        <div class="card-section">
          <div class="plant-image-container">
            <el-image 
              v-if="plant.image_path"
              :src="plant.image_path" 
              :preview-src-list="[plant.image_path]"
              fit="cover"
              class="plant-image"
            />
            <div v-else class="plant-placeholder">
              <el-icon :size="80" color="#c8e6c9"><Tree /></el-icon>
              <span>暂无图片</span>
            </div>
          </div>
        </div>

        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><InfoFilled /></el-icon>
            基本信息
          </div>
          
          <el-descriptions :column="1" border>
            <el-descriptions-item label="植物名称">{{ plant.name }}</el-descriptions-item>
            <el-descriptions-item label="植物种类">{{ plant.species }}</el-descriptions-item>
            <el-descriptions-item label="位置类型">
              <el-tag :type="plant.is_public ? 'success' : 'info'">
                {{ plant.is_public ? '公区绿植' : '私人绿植' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="光照条件">
              <span class="light-condition">
                <el-icon v-if="plant.light_condition === 'full_sun'"><Sunny /></el-icon>
                <el-icon v-else-if="plant.light_condition === 'partial_sun'"><Cloudy /></el-icon>
                <el-icon v-else><Moon /></el-icon>
                {{ getLightText(plant.light_condition) }}
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="土壤湿度">
              <el-progress 
                :percentage="plant.soil_moisture || 0" 
                :color="getMoistureColor(plant.soil_moisture)"
                :stroke-width="16"
              />
            </el-descriptions-item>
            <el-descriptions-item label="位置描述">{{ plant.location_description || '未提供' }}</el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ formatDate(plant.created_at) }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="card-section action-section">
          <el-row :gutter="12">
            <el-col :span="12">
              <el-button type="primary" size="large" @click="showCareDialog" class="action-btn">
                <el-icon><EditPen /></el-icon>
                记录养护
              </el-button>
            </el-col>
            <el-col :span="12">
              <el-button 
                type="success" 
                size="large" 
                @click="claimPlant" 
                class="action-btn"
                v-if="plant.is_public && !plant.claimed"
              >
                <el-icon><User /></el-icon>
                认领养护
              </el-button>
            </el-col>
          </el-row>
        </div>
      </el-col>

      <el-col :span="16">
        <el-tabs v-model="activeTab" class="detail-tabs">
          <el-tab-pane label="预测预警" name="predictions">
            <div class="card-section">
              <div class="section-title">
                <el-icon :size="20" color="#4CAF50"><TrendCharts /></el-icon>
                未来3天预测
              </div>
              
              <div v-if="predictions.length > 0" class="predictions-grid">
                <div 
                  v-for="(pred, index) in predictions" 
                  :key="index" 
                  class="prediction-card"
                  :class="`risk-${pred.risk_level}`"
                >
                  <div class="prediction-header">
                    <div class="prediction-date">
                      {{ formatDate(pred.prediction_date) }}
                    </div>
                    <el-tag :type="getRiskType(pred.risk_level)" size="large">
                      {{ getRiskText(pred.risk_level) }}
                    </el-tag>
                  </div>
                  
                  <div class="prediction-body">
                    <div class="risk-item">
                      <div class="risk-label">
                        <el-icon color="#f56c6c"><Bug /></el-icon>
                        病虫害风险
                      </div>
                      <el-progress 
                        :percentage="Math.round(pred.pest_risk * 100)" 
                        :color="getRiskColor(pred.pest_risk)"
                        :stroke-width="12"
                      />
                    </div>
                    
                    <div class="risk-item">
                      <div class="risk-label">
                        <el-icon color="#409eff"><WaterMelon /></el-icon>
                        浇水需求
                      </div>
                      <el-progress 
                        :percentage="Math.round(pred.watering_need * 100)" 
                        :color="getWateringColor(pred.watering_need)"
                        :stroke-width="12"
                      />
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-else class="empty-container">
                <el-empty description="暂无预测数据" />
              </div>

              <el-divider />

              <div class="section-title">
                <el-icon :size="20" color="#4CAF50"><Lightning /></el-icon>
                养护建议
              </div>
              
              <div v-if="recommendations.length > 0" class="recommendations">
                <div 
                  v-for="(rec, index) in recommendations" 
                  :key="index" 
                  class="recommendation-item"
                  :class="rec.priority"
                >
                  <div class="rec-icon">
                    <el-icon v-if="rec.priority === 'high'" color="#f56c6c"><WarningFilled /></el-icon>
                    <el-icon v-else-if="rec.priority === 'medium'" color="#e6a23c"><InfoFilled /></el-icon>
                    <el-icon v-else color="#67c23a"><CircleCheckFilled /></el-icon>
                  </div>
                  <div class="rec-content">
                    <div class="rec-type">{{ rec.type === 'pest' ? '病虫害' : '浇水' }}</div>
                    <div class="rec-message">{{ rec.message }}</div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="养护日志" name="logs">
            <div class="card-section">
              <div class="section-title">
                <el-icon :size="20" color="#4CAF50"><Document /></el-icon>
                养护记录
                <el-button type="primary" size="small" @click="showCareDialog" style="margin-left: auto;">
                  <el-icon><Plus /></el-icon>
                  添加记录
                </el-button>
              </div>
              
              <div v-if="logs.length > 0" class="logs-timeline">
                <el-timeline>
                  <el-timeline-item 
                    v-for="(log, index) in logs" 
                    :key="log.id"
                    :timestamp="formatDateTime(log.created_at)"
                    placement="top"
                    :type="getLogType(log.action)"
                    :icon="getLogIcon(log.action)"
                  >
                    <el-card shadow="hover" class="log-card">
                      <div class="log-header">
                        <span class="log-action">{{ getActionText(log.action) }}</span>
                        <el-tag size="small">{{ getActionType(log.action) }}</el-tag>
                      </div>
                      <div class="log-details" v-if="log.details">
                        {{ log.details }}
                      </div>
                      <div class="log-meta">
                        <span v-if="log.soil_moisture_before !== null">
                          湿度: {{ log.soil_moisture_before || '-' }}% → {{ log.soil_moisture_after || '-' }}%
                        </span>
                      </div>
                    </el-card>
                  </el-timeline-item>
                </el-timeline>
              </div>
              
              <div v-else class="empty-container">
                <el-empty description="暂无养护记录" />
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="天气信息" name="weather">
            <div class="card-section">
              <div class="section-title">
                <el-icon :size="20" color="#4CAF50"><Sunny /></el-icon>
                未来3天天气预报
              </div>
              
              <div v-if="weatherForecast.length > 0" class="weather-grid">
                <div 
                  v-for="(day, index) in weatherForecast" 
                  :key="index" 
                  class="weather-card"
                >
                  <div class="weather-date">{{ formatDate(day.date) }}</div>
                  <div class="weather-icon">
                    <el-icon :size="48">{{ getWeatherIcon(day.dominant_condition) }}</el-icon>
                  </div>
                  <div class="weather-condition">{{ day.dominant_condition }}</div>
                  <div class="weather-temp">
                    <span class="temp-high">{{ Math.round(day.max_temperature) }}°</span>
                    <span class="temp-low">/ {{ Math.round(day.min_temperature) }}°</span>
                  </div>
                  <div class="weather-details">
                    <div class="detail-item">
                      <el-icon><WaterMelon /></el-icon>
                      湿度 {{ day.avg_humidity }}%
                    </div>
                    <div class="detail-item">
                      <el-icon><Rainy /></el-icon>
                      降水 {{ day.total_precipitation }}mm
                    </div>
                    <div class="detail-item">
                      <el-icon><WindPower /></el-icon>
                      风速 {{ day.avg_wind_speed }}m/s
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-else class="empty-container">
                <el-empty description="暂无天气数据" />
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-col>
    </el-row>

    <el-dialog v-model="careDialogVisible" title="记录养护" width="500px">
      <el-form 
        ref="careFormRef"
        :model="careForm" 
        :rules="careRules" 
        label-position="top"
      >
        <el-form-item label="养护类型" prop="action">
          <el-select v-model="careForm.action" placeholder="请选择养护类型" size="large" style="width: 100%;">
            <el-option label="浇水" value="water">
              <template #default>
                <el-icon><WaterMelon /></el-icon> 浇水
              </template>
            </el-option>
            <el-option label="施肥" value="fertilize">
              <template #default>
                <el-icon><Flask /></el-icon> 施肥
              </template>
            </el-option>
            <el-option label="修剪" value="prune">
              <template #default>
                <el-icon><Scissor /></el-icon> 修剪
              </template>
            </el-option>
            <el-option label="检查" value="check">
              <template #default>
                <el-icon><View /></el-icon> 检查
              </template>
            </el-option>
            <el-option label="防治病虫害" value="treat">
              <template #default>
                <el-icon><Bug /></el-icon> 防治病虫害
              </template>
            </el-option>
          </el-select>
        </el-form-item>

        <el-form-item label="土壤湿度 (%)" prop="soil_moisture_after">
          <el-slider 
            v-model="careForm.soil_moisture_after" 
            :min="0" 
            :max="100"
            :show-input="true"
          />
        </el-form-item>

        <el-form-item label="养护详情">
          <el-input 
            v-model="careForm.details" 
            type="textarea"
            :rows="3"
            placeholder="记录本次养护的详细情况..."
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="careDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitCareLog">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '@/utils/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()
const route = useRoute()

const plantId = computed(() => route.params.id)
const loading = ref(true)
const submitting = ref(false)

const plant = ref(null)
const logs = ref([])
const predictions = ref([])
const weatherForecast = ref([])

const activeTab = ref('predictions')
const careDialogVisible = ref(false)
const careFormRef = ref(null)

const careForm = reactive({
  action: '',
  soil_moisture_after: 50,
  details: ''
})

const careRules = {
  action: [
    { required: true, message: '请选择养护类型', trigger: 'change' }
  ]
}

const recommendations = computed(() => {
  if (predictions.value.length === 0) return []
  
  const latest = predictions.value[predictions.value.length - 1]
  const recs = []
  
  if (latest.pest_risk > 0.7) {
    recs.push({
      type: 'pest',
      priority: 'high',
      message: '高病虫害风险！请立即检查叶片是否有虫害迹象，建议使用杀虫剂或生物防治方法。'
    })
  } else if (latest.pest_risk > 0.4) {
    recs.push({
      type: 'pest',
      priority: 'medium',
      message: '中等病虫害风险。建议预防性喷洒防虫药剂，定期检查叶片背面。'
    })
  }
  
  if (latest.watering_need > 0.7) {
    recs.push({
      type: 'water',
      priority: 'high',
      message: '需要立即浇水！土壤湿度严重不足，可能影响植物健康。'
    })
  } else if (latest.watering_need > 0.4) {
    recs.push({
      type: 'water',
      priority: 'medium',
      message: '近期需要浇水。建议检查土壤湿度，适时补充水分。'
    })
  } else {
    recs.push({
      type: 'water',
      priority: 'low',
      message: '水分充足。继续保持当前浇水频率即可。'
    })
  }
  
  return recs
})

async function fetchPlantData() {
  loading.value = true
  try {
    const response = await api.get(`/api/plants/${plantId.value}`)
    plant.value = response.data
    logs.value = response.data.logs || []
    predictions.value = response.data.predictions || []
    
    await fetchWeather()
  } catch (error) {
    console.error('Failed to fetch plant data:', error)
    ElMessage.error('获取植物数据失败')
  } finally {
    loading.value = false
  }
}

async function fetchWeather() {
  if (!plant.value) return
  
  try {
    const response = await api.get(`/api/weather/${plant.value.latitude}/${plant.value.longitude}`)
    weatherForecast.value = response.data.daily_summary || []
  } catch (error) {
    console.error('Failed to fetch weather:', error)
  }
}

function goBack() {
  router.back()
}

function getRiskType(riskLevel) {
  if (riskLevel === 'high') return 'danger'
  if (riskLevel === 'medium') return 'warning'
  return 'success'
}

function getRiskText(riskLevel) {
  if (riskLevel === 'high') return '高风险'
  if (riskLevel === 'medium') return '中风险'
  return '低风险'
}

function getRiskColor(risk) {
  if (risk > 0.7) return '#f56c6c'
  if (risk > 0.4) return '#e6a23c'
  return '#67c23a'
}

function getWateringColor(need) {
  if (need > 0.7) return '#e6a23c'
  if (need > 0.4) return '#409eff'
  return '#909399'
}

function getLightText(condition) {
  if (condition === 'full_sun') return '全日照'
  if (condition === 'partial_sun') return '半日照'
  if (condition === 'shade') return '阴凉处'
  return '未记录'
}

function getMoistureColor(moisture) {
  if (!moisture) return '#909399'
  if (moisture < 30) return '#f56c6c'
  if (moisture < 50) return '#e6a23c'
  if (moisture > 80) return '#409eff'
  return '#67c23a'
}

function formatDate(dateStr) {
  return dayjs(dateStr).format('YYYY年MM月DD日')
}

function formatDateTime(dateStr) {
  return dayjs(dateStr).format('YYYY-MM-DD HH:mm')
}

function getLogType(action) {
  if (action === 'water') return 'primary'
  if (action === 'fertilize') return 'success'
  if (action === 'prune') return 'warning'
  if (action === 'treat') return 'danger'
  return 'info'
}

function getActionText(action) {
  const map = {
    water: '浇水',
    fertilize: '施肥',
    prune: '修剪',
    check: '检查',
    treat: '防治病虫害'
  }
  return map[action] || action
}

function getActionType(action) {
  const map = {
    water: 'primary',
    fertilize: 'success',
    prune: 'warning',
    check: 'info',
    treat: 'danger'
  }
  return map[action] || 'info'
}

function getWeatherIcon(condition) {
  if (condition === 'Clear') return 'Sunny'
  if (condition === 'Clouds') return 'Cloudy'
  if (condition === 'Rain') return 'Rainy'
  if (condition === 'Snow') return 'Snowy'
  return 'PartlyCloudy'
}

function showCareDialog() {
  careForm.action = ''
  careForm.soil_moisture_after = plant.value?.soil_moisture || 50
  careForm.details = ''
  careDialogVisible.value = true
}

async function submitCareLog() {
  const valid = await careFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await api.post(`/api/plants/${plantId.value}/logs`, careForm)
    ElMessage.success('养护记录已保存！')
    careDialogVisible.value = false
    fetchPlantData()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '保存失败')
  } finally {
    submitting.value = false
  }
}

async function claimPlant() {
  try {
    await ElMessageBox.confirm(
      `确定要认领养护「${plant.value.name}」吗？`,
      '确认认领',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await api.post(`/api/plants/${plantId.value}/claim`)
    ElMessage.success('认领成功！')
    plant.value.claimed = true
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '认领失败')
    }
  }
}

onMounted(() => {
  fetchPlantData()
})
</script>

<style scoped>
.plant-detail-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
}

.plant-name {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  margin: 0 16px;
}

.plant-tags {
  display: flex;
  gap: 8px;
}

.plant-image-container {
  text-align: center;
}

.plant-image {
  width: 100%;
  max-height: 300px;
  border-radius: 8px;
}

.plant-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: #f5f5f5;
  border-radius: 8px;
  color: #909399;
}

.plant-placeholder span {
  margin-top: 12px;
}

.light-condition {
  display: flex;
  align-items: center;
  gap: 6px;
}

.action-section {
  text-align: center;
}

.action-btn {
  width: 100%;
}

.detail-tabs {
  background: white;
  border-radius: 8px;
  padding: 0 20px;
}

:deep(.el-tabs__header) {
  margin: 0;
}

.predictions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.prediction-card {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 20px;
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.prediction-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.prediction-card.risk-high {
  border-color: #f56c6c;
  background: #fef0f0;
}

.prediction-card.risk-medium {
  border-color: #e6a23c;
  background: #fdf6ec;
}

.prediction-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.prediction-date {
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.prediction-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.risk-item .risk-label {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  font-size: 13px;
  color: #666;
}

.recommendations {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  border-radius: 8px;
}

.recommendation-item.high {
  background: #fef0f0;
  border-left: 4px solid #f56c6c;
}

.recommendation-item.medium {
  background: #fdf6ec;
  border-left: 4px solid #e6a23c;
}

.recommendation-item.low {
  background: #f0f9eb;
  border-left: 4px solid #67c23a;
}

.rec-icon {
  font-size: 24px;
  margin-top: 2px;
}

.rec-type {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.rec-message {
  color: #333;
  line-height: 1.6;
}

.logs-timeline {
  padding: 20px 0;
}

.log-card {
  margin-left: 16px;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.log-action {
  font-weight: 600;
  color: #333;
}

.log-details {
  color: #666;
  margin-bottom: 8px;
  font-size: 14px;
}

.log-meta {
  color: #909399;
  font-size: 13px;
}

.weather-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.weather-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 24px;
  color: white;
  text-align: center;
}

.weather-date {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 12px;
}

.weather-icon {
  margin: 8px 0;
}

.weather-condition {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 8px;
}

.weather-temp {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 16px;
}

.temp-high {
  font-size: 36px;
}

.temp-low {
  font-size: 24px;
  opacity: 0.8;
}

.weather-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 13px;
  opacity: 0.9;
}

.detail-item {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
</style>
