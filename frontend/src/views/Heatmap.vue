<template>
  <div class="heatmap-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><DataLine /></el-icon>
      时间轴热力图
      <span class="subtitle">展示未来7天各区域绿植健康风险预测</span>
    </div>

    <el-row :gutter="24">
      <el-col :span="16">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><MapLocation /></el-icon>
            风险热力地图
          </div>
          
          <div class="chart-container">
            <div ref="mapRef" class="heatmap-leaflet"></div>
            <div class="heatmap-legend">
              <div class="legend-title">风险等级</div>
              <div class="legend-scale">
                <div class="scale-item" v-for="(item, index) in riskScale" :key="index">
                  <span class="scale-color" :style="{ background: item.color }"></span>
                  <span class="scale-label">{{ item.label }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :span="8">
        <div class="card-section time-selector">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Calendar /></el-icon>
            时间选择
          </div>
          
          <div class="date-buttons">
            <el-button 
              v-for="(date, index) in dates" 
              :key="index"
              :type="selectedDateIndex === index ? 'primary' : 'default'"
              @click="selectedDateIndex = index"
              class="date-btn"
            >
              <div class="date-day">{{ date.day }}</div>
              <div class="date-date">{{ date.date }}</div>
            </el-button>
          </div>
          
          <el-divider />
          
          <div class="risk-summary">
            <div class="summary-item high">
              <div class="summary-icon">
                <el-icon :size="24"><WarningFilled /></el-icon>
              </div>
              <div class="summary-content">
                <div class="summary-count">{{ riskStats.high }}</div>
                <div class="summary-label">高风险</div>
              </div>
            </div>
            <div class="summary-item medium">
              <div class="summary-icon">
                <el-icon :size="24"><InfoFilled /></el-icon>
              </div>
              <div class="summary-content">
                <div class="summary-count">{{ riskStats.medium }}</div>
                <div class="summary-label">中风险</div>
              </div>
            </div>
            <div class="summary-item low">
              <div class="summary-icon">
                <el-icon :size="24"><CircleCheckFilled /></el-icon>
              </div>
              <div class="summary-content">
                <div class="summary-count">{{ riskStats.low }}</div>
                <div class="summary-label">低风险</div>
              </div>
            </div>
          </div>
        </div>

        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Warning /></el-icon>
            高风险预警列表
          </div>
          
          <div class="warning-list">
            <div 
              v-for="plant in highRiskPlants" 
              :key="plant.id" 
              class="warning-item"
              @click="viewPlant(plant.id)"
            >
              <el-avatar :size="40" class="warning-avatar">
                <img v-if="plant.image_path" :src="plant.image_path" :alt="plant.name" />
                <el-icon v-else><Tree /></el-icon>
              </el-avatar>
              <div class="warning-info">
                <div class="warning-name">{{ plant.name }}</div>
                <div class="warning-location">{{ plant.location_description || '位置未知' }}</div>
              </div>
              <el-tag type="danger" size="small" class="warning-tag">
                高风险
              </el-tag>
            </div>
          </div>
          
          <div v-if="highRiskPlants.length === 0" class="empty-container">
            <el-empty description="暂无高风险预警" :image-size="60" />
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top: 24px;">
      <el-col :span="24">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><TrendCharts /></el-icon>
            趋势分析图表
          </div>
          
          <el-tabs v-model="activeTab">
            <el-tab-pane label="病虫害风险趋势" name="pest">
              <div class="chart-wrapper">
                <Line :data="pestChartData" :options="chartOptions" />
              </div>
            </el-tab-pane>
            <el-tab-pane label="浇水需求趋势" name="water">
              <div class="chart-wrapper">
                <Line :data="waterChartData" :options="chartOptions" />
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/utils/api'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import L from 'leaflet'
import dayjs from 'dayjs'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const router = useRouter()

const mapRef = ref(null)
let map = null
let markers = []

const heatmapData = ref([])
const selectedDateIndex = ref(0)
const activeTab = ref('pest')

const dates = computed(() => {
  const result = []
  for (let i = 0; i < 7; i++) {
    const date = dayjs().add(i, 'day')
    result.push({
      day: date.format('ddd'),
      date: date.format('M/D'),
      full: date.format('YYYY-MM-DD')
    })
  }
  return result
})

const riskScale = [
  { color: '#67c23a', label: '低风险' },
  { color: '#e6a23c', label: '中风险' },
  { color: '#f56c6c', label: '高风险' }
]

const currentDatePlants = computed(() => {
  const date = dates.value[selectedDateIndex.value]?.full
  if (!date || heatmapData.value.length === 0) return []
  
  return heatmapData.value.map(plant => {
    const dayData = plant.daily_data.find(d => d.date.startsWith(date))
    return {
      ...plant,
      risk_level: dayData?.risk_level || 'low',
      pest_risk: dayData?.pest_risk || 0,
      watering_need: dayData?.watering_need || 0
    }
  })
})

const riskStats = computed(() => {
  const plants = currentDatePlants.value
  return {
    high: plants.filter(p => p.risk_level === 'high').length,
    medium: plants.filter(p => p.risk_level === 'medium').length,
    low: plants.filter(p => p.risk_level === 'low').length
  }
})

const highRiskPlants = computed(() => {
  return currentDatePlants.value.filter(p => p.risk_level === 'high').slice(0, 10)
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top'
    },
    tooltip: {
      mode: 'index',
      intersect: false
    }
  },
  scales: {
    y: {
      beginAtZero: true,
      max: 100,
      ticks: {
        callback: (value) => value + '%'
      }
    }
  },
  interaction: {
    mode: 'nearest',
    axis: 'x',
    intersect: false
  }
}

const pestChartData = computed(() => {
  const labels = dates.value.map(d => d.date)
  const datasets = []
  
  if (heatmapData.value.length > 0) {
    const colors = ['#f56c6c', '#e6a23c', '#409eff', '#909399', '#67c23a']
    
    heatmapData.value.slice(0, 5).forEach((plant, index) => {
      datasets.push({
        label: plant.name,
        data: plant.daily_data.map(d => Math.round(d.pest_risk * 100)),
        borderColor: colors[index],
        backgroundColor: colors[index] + '20',
        fill: true,
        tension: 0.4
      })
    })
  }
  
  return { labels, datasets }
})

const waterChartData = computed(() => {
  const labels = dates.value.map(d => d.date)
  const datasets = []
  
  if (heatmapData.value.length > 0) {
    const colors = ['#e6a23c', '#409eff', '#67c23a', '#909399', '#f56c6c']
    
    heatmapData.value.slice(0, 5).forEach((plant, index) => {
      datasets.push({
        label: plant.name,
        data: plant.daily_data.map(d => Math.round(d.watering_need * 100)),
        borderColor: colors[index],
        backgroundColor: colors[index] + '20',
        fill: true,
        tension: 0.4
      })
    })
  }
  
  return { labels, datasets }
})

function initMap() {
  map = L.map(mapRef.value).setView([39.9042, 116.4074], 13)
  
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map)
}

function updateMapMarkers() {
  markers.forEach(marker => map.removeLayer(marker))
  markers = []
  
  currentDatePlants.value.forEach(plant => {
    const color = getRiskColor(plant.risk_level)
    const riskValue = Math.max(plant.pest_risk || 0, plant.watering_need || 0)
    
    const iconSize = 30 + riskValue * 40
    
    const icon = L.divIcon({
      className: 'heatmap-marker',
      html: `<div style="
        background-color: ${color}; 
        width: ${iconSize}px; 
        height: ${iconSize}px; 
        border-radius: 50%; 
        display: flex; 
        align-items: center; 
        justify-content: center; 
        border: 3px solid white; 
        box-shadow: 0 0 15px ${color}80;
        opacity: 0.85;
      ">
        <span style="color: white; font-size: ${iconSize * 0.4}px;">${getRiskEmoji(plant.risk_level)}</span>
      </div>`,
      iconSize: [iconSize, iconSize],
      iconAnchor: [iconSize / 2, iconSize / 2]
    })
    
    const marker = L.marker([plant.latitude, plant.longitude], { icon })
      .addTo(map)
      .bindPopup(`
        <div style="min-width: 180px;">
          <h4 style="margin: 0 0 8px; color: #333;">${plant.name}</h4>
          <p style="margin: 0 0 4px; color: #666; font-size: 13px;">${plant.species}</p>
          <div style="display: flex; gap: 8px; margin-top: 8px;">
            <span style="
              padding: 2px 8px; 
              background: ${color}; 
              color: white; 
              border-radius: 4px; 
              font-size: 12px;
            ">
              ${getRiskText(plant.risk_level)}
            </span>
          </div>
          <button onclick="window.viewPlantById(${plant.id})" style="
            background: #4CAF50; 
            color: white; 
            border: none; 
            padding: 6px 12px; 
            border-radius: 4px; 
            cursor: pointer;
            margin-top: 12px;
            width: 100%;
          ">
            查看详情
          </button>
        </div>
      `)
    
    marker.on('click', () => {})
    markers.push(marker)
  })
}

function getRiskColor(riskLevel) {
  if (riskLevel === 'high') return '#f56c6c'
  if (riskLevel === 'medium') return '#e6a23c'
  return '#67c23a'
}

function getRiskEmoji(riskLevel) {
  if (riskLevel === 'high') return '⚠️'
  if (riskLevel === 'medium') return '⚡'
  return '✓'
}

function getRiskText(riskLevel) {
  if (riskLevel === 'high') return '高风险'
  if (riskLevel === 'medium') return '中风险'
  return '低风险'
}

async function fetchHeatmapData() {
  try {
    const response = await api.get('/api/heatmap?days=7')
    heatmapData.value = response.data
    await nextTick()
    updateMapMarkers()
  } catch (error) {
    console.error('Failed to fetch heatmap data:', error)
  }
}

function viewPlant(plantId) {
  router.push(`/plants/${plantId}`)
}

window.viewPlantById = function(plantId) {
  router.push(`/plants/${plantId}`)
}

watch(selectedDateIndex, () => {
  updateMapMarkers()
})

onMounted(() => {
  nextTick(() => {
    initMap()
    fetchHeatmapData()
  })
})
</script>

<style scoped>
.heatmap-page {
  max-width: 1400px;
  margin: 0 auto;
}

.subtitle {
  margin-left: 16px;
  font-size: 14px;
  color: #909399;
  font-weight: normal;
}

.chart-container {
  position: relative;
  height: 500px;
  border-radius: 8px;
  overflow: hidden;
}

.heatmap-leaflet {
  width: 100%;
  height: 100%;
}

.heatmap-legend {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background: white;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
}

.legend-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  font-size: 14px;
}

.legend-scale {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.scale-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.scale-color {
  width: 24px;
  height: 24px;
  border-radius: 50%;
}

.scale-label {
  font-size: 13px;
  color: #666;
}

.time-selector {
  padding: 20px;
}

.date-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.date-btn {
  width: 100%;
  height: 60px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 8px;
}

.date-day {
  font-size: 12px;
  color: #909399;
}

.date-date {
  font-size: 16px;
  font-weight: 600;
}

.risk-summary {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
}

.summary-item.high {
  background: #fef0f0;
}

.summary-item.medium {
  background: #fdf6ec;
}

.summary-item.low {
  background: #f0f9eb;
}

.summary-icon {
  color: inherit;
}

.summary-item.high .summary-icon { color: #f56c6c; }
.summary-item.medium .summary-icon { color: #e6a23c; }
.summary-item.low .summary-icon { color: #67c23a; }

.summary-content {
  flex: 1;
}

.summary-count {
  font-size: 28px;
  font-weight: 700;
}

.summary-item.high .summary-count { color: #f56c6c; }
.summary-item.medium .summary-count { color: #e6a23c; }
.summary-item.low .summary-count { color: #67c23a; }

.summary-label {
  font-size: 13px;
  color: #909399;
}

.warning-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.warning-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background: #fef0f0;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.warning-item:hover {
  background: #fde2e2;
}

.warning-avatar {
  background-color: #fab6b6;
  margin-right: 12px;
}

.warning-info {
  flex: 1;
  min-width: 0;
}

.warning-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.warning-location {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.warning-tag {
  flex-shrink: 0;
}

.chart-wrapper {
  height: 350px;
  padding: 16px;
}
</style>
