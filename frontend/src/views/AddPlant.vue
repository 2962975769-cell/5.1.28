<template>
  <div class="add-plant-page">
    <div class="page-title">
      <el-icon :size="28" color="#4CAF50"><Plus /></el-icon>
      添加新绿植
    </div>

    <el-row :gutter="24">
      <el-col :span="12">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><EditPen /></el-icon>
            基本信息
          </div>

          <el-form 
            ref="plantFormRef"
            :model="plantForm" 
            :rules="plantRules" 
            label-position="top"
            class="plant-form"
          >
            <el-form-item label="植物名称" prop="name">
              <el-input 
                v-model="plantForm.name" 
                placeholder="请输入植物名称"
                size="large"
              />
            </el-form-item>

            <el-form-item label="植物种类" prop="species">
              <el-select 
                v-model="plantForm.species" 
                placeholder="请选择或输入植物种类"
                size="large"
                filterable
                allow-create
                style="width: 100%;"
              >
                <el-option label="玫瑰" value="rose" />
                <el-option label="番茄" value="tomato" />
                <el-option label="罗勒" value="basil" />
                <el-option label="兰花" value="orchid" />
                <el-option label="多肉" value="succulent" />
                <el-option label="蕨类" value="fern" />
                <el-option label="薰衣草" value="lavender" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>

            <el-form-item label="位置类型" prop="location_type">
              <el-radio-group v-model="plantForm.location_type" size="large">
                <el-radio label="public">
                  <el-icon><OfficeBuilding /></el-icon>
                  公共区域
                </el-radio>
                <el-radio label="private">
                  <el-icon><HomeFilled /></el-icon>
                  私人区域
                </el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="光照条件" prop="light_condition">
              <el-select 
                v-model="plantForm.light_condition" 
                placeholder="请选择光照条件"
                size="large"
                style="width: 100%;"
              >
                <el-option label="全日照" value="full_sun">
                  <template #default>
                    <el-icon><Sunny /></el-icon> 全日照（6小时以上）
                  </template>
                </el-option>
                <el-option label="半日照" value="partial_sun">
                  <template #default>
                    <el-icon><Cloudy /></el-icon> 半日照（3-6小时）
                  </template>
                </el-option>
                <el-option label="阴凉" value="shade">
                  <template #default>
                    <el-icon><Moon /></el-icon> 阴凉处（3小时以下）
                  </template>
                </el-option>
              </el-select>
            </el-form-item>

            <el-form-item label="土壤湿度 (%)" prop="soil_moisture">
              <el-slider 
                v-model="plantForm.soil_moisture" 
                :min="0" 
                :max="100"
                :show-input="true"
                :marks="sliderMarks"
              />
            </el-form-item>

            <el-form-item label="位置描述" prop="location_description">
              <el-input 
                v-model="plantForm.location_description" 
                type="textarea"
                :rows="3"
                placeholder="请描述具体位置，例如：小区花园北侧、3号楼前花坛等"
                size="large"
              />
            </el-form-item>

            <el-form-item label="设为公区绿植" prop="is_public">
              <el-switch 
                v-model="plantForm.is_public" 
                active-text="是（可认领）"
                inactive-text="否"
              />
              <div class="form-tip">
                设为公区绿植后，其他用户可以认领并协助养护
              </div>
            </el-form-item>
          </el-form>
        </div>
      </el-col>

      <el-col :span="12">
        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><MapLocation /></el-icon>
            地图定位
          </div>
          
          <div class="map-select-container">
            <div class="map-instructions">
              <el-icon><InfoFilled /></el-icon>
              点击地图选择植物位置，或手动输入经纬度
            </div>
            
            <div ref="mapRef" class="selection-map"></div>
            
            <el-row :gutter="16" class="coord-inputs">
              <el-col :span="12">
                <el-form-item label="纬度">
                  <el-input-number 
                    v-model="plantForm.latitude" 
                    :precision="6"
                    :min="-90"
                    :max="90"
                    :step="0.0001"
                    size="large"
                    style="width: 100%;"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="经度">
                  <el-input-number 
                    v-model="plantForm.longitude" 
                    :precision="6"
                    :min="-180"
                    :max="180"
                    :step="0.0001"
                    size="large"
                    style="width: 100%;"
                  />
                </el-form-item>
              </el-col>
            </el-row>
          </div>
        </div>

        <div class="card-section">
          <div class="section-title">
            <el-icon :size="20" color="#4CAF50"><Picture /></el-icon>
            上传图片
          </div>
          
          <el-upload
            class="image-uploader"
            drag
            :auto-upload="false"
            :limit="1"
            :on-change="handleImageChange"
            :on-exceed="handleExceed"
            accept="image/*"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传 jpg/png/gif 文件，且不超过 16MB
              </div>
            </template>
          </el-upload>
          
          <div v-if="previewImage" class="image-preview">
            <el-image 
              :src="previewImage" 
              :preview-src-list="[previewImage]"
              fit="cover"
              class="preview-img"
            />
            <el-button type="danger" size="small" @click="removeImage" class="remove-btn">
              <el-icon><Delete /></el-icon>
              移除
            </el-button>
          </div>
        </div>

        <div class="action-buttons">
          <el-button size="large" @click="goBack">取消</el-button>
          <el-button type="primary" size="large" :loading="loading" @click="handleSubmit">
            添加绿植
          </el-button>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/utils/api'
import { ElMessage } from 'element-plus'
import L from 'leaflet'

const router = useRouter()

const plantFormRef = ref(null)
const mapRef = ref(null)
let map = null
let marker = null

const loading = ref(false)
const previewImage = ref(null)
const imageFile = ref(null)

const plantForm = reactive({
  name: '',
  species: '',
  location_type: 'public',
  light_condition: 'partial_sun',
  soil_moisture: 50,
  latitude: 39.9042,
  longitude: 116.4074,
  location_description: '',
  is_public: true
})

const sliderMarks = {
  0: '干燥',
  30: '偏干',
  50: '适中',
  70: '偏湿',
  100: '饱和'
}

const plantRules = {
  name: [
    { required: true, message: '请输入植物名称', trigger: 'blur' },
    { min: 1, max: 100, message: '名称长度在 1 到 100 个字符', trigger: 'blur' }
  ],
  species: [
    { required: true, message: '请选择植物种类', trigger: 'change' }
  ],
  location_type: [
    { required: true, message: '请选择位置类型', trigger: 'change' }
  ],
  latitude: [
    { required: true, message: '请输入纬度', trigger: 'blur' }
  ],
  longitude: [
    { required: true, message: '请输入经度', trigger: 'blur' }
  ]
}

function initMap() {
  map = L.map(mapRef.value).setView([plantForm.latitude, plantForm.longitude], 13)
  
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map)
  
  updateMarker()
  
  map.on('click', (e) => {
    plantForm.latitude = e.latlng.lat
    plantForm.longitude = e.latlng.lng
    updateMarker()
  })
}

function updateMarker() {
  if (marker) {
    marker.setLatLng([plantForm.latitude, plantForm.longitude])
  } else {
    const icon = L.divIcon({
      className: 'custom-marker',
      html: `<div style="background-color: #4CAF50; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 4px solid white; box-shadow: 0 2px 10px rgba(0,0,0,0.3);">
        <span style="color: white; font-size: 20px;">🌱</span>
      </div>`,
      iconSize: [40, 40],
      iconAnchor: [20, 20]
    })
    
    marker = L.marker([plantForm.latitude, plantForm.longitude], { 
      icon,
      draggable: true 
    }).addTo(map)
    
    marker.on('dragend', (e) => {
      plantForm.latitude = e.target.getLatLng().lat
      plantForm.longitude = e.target.getLatLng().lng
    })
  }
}

watch([() => plantForm.latitude, () => plantForm.longitude], () => {
  if (map && marker) {
    marker.setLatLng([plantForm.latitude, plantForm.longitude])
    map.setView([plantForm.latitude, plantForm.longitude], map.getZoom())
  }
})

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
}

async function handleSubmit() {
  const valid = await plantFormRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true

  try {
    const formData = new FormData()
    
    Object.keys(plantForm).forEach(key => {
      formData.append(key, plantForm[key])
    })
    
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
    
    const response = await api.post('/api/plants', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    ElMessage.success('绿植添加成功！')
    router.push('/map')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '添加失败')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}

onMounted(() => {
  nextTick(() => {
    initMap()
  })
})
</script>

<style scoped>
.add-plant-page {
  max-width: 1200px;
  margin: 0 auto;
}

.plant-form {
  padding: 8px 0;
}

:deep(.el-radio) {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-right: 24px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.map-select-container {
  padding: 8px 0;
}

.map-instructions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #e8f5e9;
  border-radius: 8px;
  margin-bottom: 16px;
  color: #2e7d32;
  font-size: 14px;
}

.selection-map {
  height: 300px;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.coord-inputs {
  margin-top: 16px;
}

:deep(.el-input-number) {
  width: 100%;
}

.image-uploader {
  width: 100%;
}

:deep(.el-upload-dragger) {
  width: 100%;
  padding: 40px;
}

.image-preview {
  position: relative;
  margin-top: 16px;
  text-align: center;
}

.preview-img {
  max-width: 100%;
  max-height: 250px;
  border-radius: 8px;
  border: 2px solid #e9ecef;
}

.remove-btn {
  position: absolute;
  top: 8px;
  right: 8px;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e9ecef;
}
</style>
