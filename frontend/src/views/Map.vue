<template>
  <div class="map-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><MapLocation /></el-icon>
      绿植地图
      <el-button type="primary" class="add-btn" @click="goToAddPlant">
        <el-icon><Plus /></el-icon>
        添加绿植
      </el-button>
    </div>

    <el-row :gutter="24">
      <el-col :span="18">
        <div class="card-section map-container">
          <div class="map-toolbar">
            <div class="map-legend">
              <div class="legend-item">
                <span class="legend-dot public"></span>
                <span>公区绿植</span>
              </div>
              <div class="legend-item">
                <span class="legend-dot private"></span>
                <span>私人绿植</span>
              </div>
              <div class="legend-item">
                <span class="legend-dot risk-high"></span>
                <span>高风险</span>
              </div>
              <div class="legend-item">
                <span class="legend-dot risk-medium"></span>
                <span>中风险</span>
              </div>
            </div>
            <div class="map-controls">
              <el-select v-model="filterType" placeholder="筛选类型" size="small" @change="filterPlants" style="width: 140px; margin-right: 12px;">
                <el-option label="全部" value="" />
                <el-option label="公区绿植" value="public" />
                <el-option label="私人绿植" value="private" />
              </el-select>
              <el-select v-model="filterRisk" placeholder="筛选风险" size="small" @change="filterPlants" style="width: 140px;">
                <el-option label="全部风险" value="" />
                <el-option label="高风险" value="high" />
                <el-option label="中风险" value="medium" />
                <el-option label="低风险" value="low" />
              </el-select>
            </div>
          </div>
          
          <div ref="mapRef" class="leaflet-map"></div>
        </div>
      </el-col>

      <el-col :span="6">
        <div class="card-section plant-sidebar">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><List /></el-icon>
            绿植列表
          </div>
          
          <div class="plant-list">
            <div 
              v-for="plant in filteredPlants" 
              :key="plant.id" 
              class="plant-item"
              :class="{ active: selectedPlant?.id === plant.id }"
              @click="selectPlant(plant)"
            >
              <el-avatar :size="40" class="plant-avatar">
                <img v-if="plant.image_path" :src="plant.image_path" :alt="plant.name" />
                <el-icon v-else><Tree /></el-icon>
              </el-avatar>
              <div class="plant-info">
                <div class="plant-name">{{ plant.name }}</div>
                <div class="plant-location">{{ plant.location_description || '位置未知' }}</div>
              </div>
              <div class="plant-status">
                <el-tag 
                  :type="getRiskType(plant.risk_level)" 
                  size="small"
                  v-if="plant.risk_level"
                >
                  {{ getRiskText(plant.risk_level) }}
                </el-tag>
                <el-tag 
                  :type="plant.is_public ? 'success' : 'info'" 
                  size="small"
                >
                  {{ plant.is_public ? '公区' : '私人' }}
                </el-tag>
              </div>
            </div>
          </div>
          
          <div v-if="filteredPlants.length === 0" class="empty-container">
            <el-empty description="暂无绿植数据" />
          </div>
        </div>
      </el-col>
    </el-row>

    <el-dialog 
      v-model="plantDetailVisible" 
      :title="selectedPlant?.name" 
      width="600px"
      destroy-on-close
    >
      <div v-if="selectedPlant" class="plant-detail-dialog">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="植物名称">{{ selectedPlant.name }}</el-descriptions-item>
          <el-descriptions-item label="植物种类">{{ selectedPlant.species }}</el-descriptions-item>
          <el-descriptions-item label="位置类型">
            <el-tag :type="selectedPlant.is_public ? 'success' : 'info'">
              {{ selectedPlant.is_public ? '公区绿植' : '私人绿植' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前风险">
            <el-tag :type="getRiskType(selectedPlant.risk_level)">
              {{ getRiskText(selectedPlant.risk_level) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="光照条件">{{ selectedPlant.light_condition || '未记录' }}</el-descriptions-item>
          <el-descriptions-item label="土壤湿度">{{ selectedPlant.soil_moisture ? selectedPlant.soil_moisture + '%' : '未记录' }}</el-descriptions-item>
          <el-descriptions-item label="位置描述" :span="2">
            {{ selectedPlant.location_description || '未提供位置描述' }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>养护预测</el-divider>
        
        <div v-if="plantPredictions.length > 0" class="predictions-section">
          <div class="prediction-timeline">
            <div 
              v-for="(pred, index) in plantPredictions" 
              :key="index" 
              class="timeline-item"
            >
              <div class="timeline-date">
                {{ formatDate(pred.prediction_date) }}
              </div>
              <div class="timeline-content">
                <div class="risk-indicators">
                  <div class="indicator">
                    <span class="label">病虫害风险</span>
                    <el-progress 
                      :percentage="Math.round(pred.pest_risk * 100)" 
                      :color="getRiskColor(pred.pest_risk)"
                      :stroke-width="12"
                    />
                  </div>
                  <div class="indicator">
                    <span class="label">浇水需求</span>
                    <el-progress 
                      :percentage="Math.round(pred.watering_need * 100)" 
                      :color="getWateringColor(pred.watering_need)"
                      :stroke-width="12"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div v-else class="no-predictions">
          <el-empty description="暂无预测数据" />
        </div>
      </div>
      
      <template #footer>
        <el-button @click="plantDetailVisible = false">关闭</el-button>
        <el-button type="primary" @click="viewPlantDetail">查看详情</el-button>
        <el-button type="success" @click="claimPlant" v-if="selectedPlant?.is_public && !selectedPlant?.claimed">
          认领养护
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/utils/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import L from 'leaflet'

const router = useRouter()

const mapRef = ref(null)
let map = null
let markers = []

const plants = ref([])
const filteredPlants = ref([])
const selectedPlant = ref(null)
const plantDetailVisible = ref(false)
const plantPredictions = ref([])
const loading = ref(false)

const filterType = ref('')
const filterRisk = ref('')

function initMap() {
  map = L.map(mapRef.value).setView([39.9042, 116.4074], 13)
  
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map)
}

async function fetchPlants() {
  try {
    const response = await api.get('/api/plants')
    plants.value = response.data
    filteredPlants.value = plants.value
    
    await nextTick()
    updateMapMarkers()
  } catch (error) {
    console.error('Failed to fetch plants:', error)
  }
}

function updateMapMarkers() {
  markers.forEach(marker => map.removeLayer(marker))
  markers = []
  
  filteredPlants.value.forEach(plant => {
    const iconColor = getMarkerColor(plant)
    const icon = L.divIcon({
      className: 'custom-marker',
      html: `<div style="background-color: ${iconColor}; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);">
        <span style="color: white; font-size: 18px;">🌳</span>
      </div>`,
      iconSize: [36, 36],
      iconAnchor: [18, 18]
    })
    
    const marker = L.marker([plant.latitude, plant.longitude], { icon })
      .addTo(map)
      .bindPopup(`
        <div style="min-width: 150px;">
          <h4 style="margin: 0 0 8px;">${plant.name}</h4>
          <p style="margin: 0 0 4px; color: #666;">${plant.species}</p>
          <p style="margin: 0 0 8px; color: #666; font-size: 12px;">${plant.location_description || ''}</p>
          <button onclick="window.selectPlantById(${plant.id})" style="background: #4CAF50; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer;">
            查看详情
          </button>
        </div>
      `)
    
    marker.on('click', () => selectPlant(plant))
    markers.push(marker)
  })
  
  if (filteredPlants.value.length > 0) {
    const bounds = L.latLngBounds(filteredPlants.value.map(p => [p.latitude, p.longitude]))
    map.fitBounds(bounds, { padding: [50, 50] })
  }
}

function getMarkerColor(plant) {
  if (plant.risk_level === 'high') return '#f56c6c'
  if (plant.risk_level === 'medium') return '#e6a23c'
  return plant.is_public ? '#67c23a' : '#409eff'
}

function filterPlants() {
  let result = plants.value
  
  if (filterType.value) {
    result = result.filter(p => 
      (filterType.value === 'public' && p.is_public) ||
      (filterType.value === 'private' && !p.is_public)
    )
  }
  
  if (filterRisk.value) {
    result = result.filter(p => p.risk_level === filterRisk.value)
  }
  
  filteredPlants.value = result
  updateMapMarkers()
}

function selectPlant(plant) {
  selectedPlant.value = plant
  map.setView([plant.latitude, plant.longitude], 15)
  fetchPlantPredictions(plant.id)
  plantDetailVisible.value = true
}

window.selectPlantById = function(plantId) {
  const plant = plants.value.find(p => p.id === plantId)
  if (plant) {
    selectPlant(plant)
  }
}

async function fetchPlantPredictions(plantId) {
  try {
    const response = await api.get(`/api/plants/${plantId}`)
    plantPredictions.value = response.data.predictions || []
  } catch (error) {
    console.error('Failed to fetch predictions:', error)
  }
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

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', weekday: 'short' })
}

function viewPlantDetail() {
  if (selectedPlant.value) {
    plantDetailVisible.value = false
    router.push(`/plants/${selectedPlant.value.id}`)
  }
}

async function claimPlant() {
  if (!selectedPlant.value) return
  
  try {
    await ElMessageBox.confirm(
      `确定要认领养护「${selectedPlant.value.name}」吗？`,
      '确认认领',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await api.post(`/api/plants/${selectedPlant.value.id}/claim`)
    ElMessage.success('认领成功！')
    plantDetailVisible.value = false
    fetchPlants()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '认领失败')
    }
  }
}

function goToAddPlant() {
  router.push('/plants/add')
}

onMounted(() => {
  nextTick(() => {
    initMap()
    fetchPlants()
  })
})
</script>

<style scoped>
.map-container {
  height: 70vh;
  display: flex;
  flex-direction: column;
}

.map-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-bottom: 1px solid #e9ecef;
  border-radius: 8px 8px 0 0;
}

.map-legend {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.legend-dot.public { background: #67c23a; }
.legend-dot.private { background: #409eff; }
.legend-dot.risk-high { background: #f56c6c; }
.legend-dot.risk-medium { background: #e6a23c; }

.leaflet-map {
  flex: 1;
  width: 100%;
  border-radius: 0 0 8px 8px;
}

.plant-sidebar {
  height: 70vh;
  display: flex;
  flex-direction: column;
}

.plant-list {
  flex: 1;
  overflow-y: auto;
  margin-top: 16px;
}

.plant-item {
  display: flex;
  align-items: flex-start;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s ease;
  margin-bottom: 8px;
  border: 1px solid transparent;
}

.plant-item:hover {
  background: #f5f5f5;
}

.plant-item.active {
  background: #e8f5e9;
  border-color: #4CAF50;
}

.plant-avatar {
  background-color: #c8e6c9;
  margin-right: 12px;
  flex-shrink: 0;
}

.plant-info {
  flex: 1;
  min-width: 0;
}

.plant-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.plant-location {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.plant-status {
  display: flex;
  flex-direction: column;
  gap: 4px;
  align-items: flex-end;
}

.add-btn {
  margin-left: auto;
}

.plant-detail-dialog {
  padding: 8px 0;
}

.predictions-section {
  margin-top: 16px;
}

.prediction-timeline {
  display: flex;
  gap: 16px;
  overflow-x: auto;
  padding-bottom: 8px;
}

.timeline-item {
  min-width: 200px;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
}

.timeline-date {
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e9ecef;
}

.risk-indicators {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.indicator .label {
  display: block;
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}

.no-predictions {
  padding: 24px 0;
}
</style>
