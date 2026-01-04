<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>动画控制</span>
      </div>
    </template>
    
    <div class="playback-controls">
      <!-- 播放/暂停按钮 -->
      <div class="control-buttons">
        <el-button-group>
          <el-tooltip content="重置">
            <el-button @click="handleReset" :disabled="!hasSteps">
              <el-icon><RefreshLeft /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-tooltip content="上一步">
            <el-button @click="handlePrevious" :disabled="!canGoPrevious">
              <el-icon><DArrowLeft /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-tooltip :content="isPlaying ? '暂停' : '播放'">
            <el-button type="primary" @click="handlePlayPause" :disabled="!hasSteps">
              <el-icon v-if="!isPlaying"><VideoPlay /></el-icon>
              <el-icon v-else><VideoPause /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-tooltip content="下一步">
            <el-button @click="handleNext" :disabled="!canGoNext">
              <el-icon><DArrowRight /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-tooltip content="跳到结尾">
            <el-button @click="handleEnd" :disabled="!hasSteps">
              <el-icon><DArrowRight /></el-icon>
            </el-button>
          </el-tooltip>
        </el-button-group>
      </div>

      <!-- 进度条 -->
      <div class="progress-section" v-if="hasSteps">
        <el-slider
          v-model="currentStepIndex"
          :min="0"
          :max="totalSteps - 1"
          :show-tooltip="true"
          :format-tooltip="formatStepTooltip"
          @change="handleSliderChange"
        />
        <div class="step-info">
          步骤: {{ currentStepIndex + 1 }} / {{ totalSteps }}
        </div>
      </div>

      <!-- 速度控制 -->
      <div class="speed-control">
        <div class="control-label">
          <el-icon><Timer /></el-icon>
          <span>播放速度</span>
        </div>
        <el-radio-group v-model="playbackSpeed" size="small">
          <el-radio-button :label="0.5">0.5x</el-radio-button>
          <el-radio-button :label="1">1x</el-radio-button>
          <el-radio-button :label="2">2x</el-radio-button>
          <el-radio-button :label="5">5x</el-radio-button>
          <el-radio-button :label="10">10x</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 显示选项 -->
      <div class="display-options">
        <el-checkbox v-model="showOpenList" @change="handleDisplayChange">显示Open列表</el-checkbox>
        <el-checkbox v-model="showClosedList" @change="handleDisplayChange">显示Closed列表</el-checkbox>
        <el-checkbox v-model="showPath" @change="handleDisplayChange">显示路径</el-checkbox>
        <el-checkbox v-model="showHeatmap" @change="handleHeatmapChange">🔥 热力图</el-checkbox>
      </div>
      
      <!-- 热力图强度控制 -->
      <div class="heatmap-control" v-if="showHeatmap">
        <div class="control-label">
          <span>热力图强度</span>
        </div>
        <el-slider
          v-model="heatmapIntensity"
          :min="0"
          :max="100"
          :show-tooltip="true"
          :format-tooltip="formatIntensityTooltip"
          @change="handleIntensityChange"
        />
      </div>
      
      <!-- 算法解释 -->
      <div class="algorithm-explanation" v-if="currentStepDescription">
        <el-alert 
          :title="currentStepDescription" 
          type="info" 
          :closable="false"
          show-icon
        />
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { 
  RefreshLeft, 
  DArrowLeft, 
  DArrowRight, 
  VideoPlay, 
  VideoPause,
  Timer 
} from '@element-plus/icons-vue'
import type { SearchStep } from '@/services/websocket'

// Props
interface Props {
  steps?: SearchStep[]
  isActive?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  steps: () => [],
  isActive: false
})

// Emits
const emit = defineEmits<{
  stepChange: [index: number, step: SearchStep]
  displayChange: [options: { showOpenList: boolean, showClosedList: boolean, showPath: boolean }]
  heatmapChange: [show: boolean]
  intensityChange: [intensity: number]
  reset: []
}>()

// 状态
const currentStepIndex = ref(0)
const isPlaying = ref(false)
const playbackSpeed = ref(1)
const showOpenList = ref(true)
const showClosedList = ref(true)
const showPath = ref(true)
const showHeatmap = ref(false)
const heatmapIntensity = ref(70)

let playbackTimer: number | null = null

// 计算属性
const hasSteps = computed(() => props.steps && props.steps.length > 0)
const totalSteps = computed(() => props.steps?.length || 0)
const canGoPrevious = computed(() => hasSteps.value && currentStepIndex.value > 0)
const canGoNext = computed(() => hasSteps.value && currentStepIndex.value < totalSteps.value - 1)

// 获取当前步骤的描述
const currentStepDescription = computed(() => {
  if (!hasSteps.value || currentStepIndex.value >= props.steps!.length) {
    return ''
  }
  return props.steps![currentStepIndex.value].description || ''
})

// 监听steps变化，自动重置
watch(() => props.steps, (newSteps) => {
  if (newSteps && newSteps.length > 0) {
    handleReset()
  }
}, { deep: true })

// 监听isActive变化，暂停播放
watch(() => props.isActive, (active) => {
  if (!active && isPlaying.value) {
    handlePlayPause()
  }
})

/**
 * 播放/暂停
 */
const handlePlayPause = () => {
  isPlaying.value = !isPlaying.value
  
  if (isPlaying.value) {
    startPlayback()
  } else {
    stopPlayback()
  }
}

/**
 * 开始播放
 */
const startPlayback = () => {
  const interval = 1000 / playbackSpeed.value // 根据速度计算间隔
  
  playbackTimer = window.setInterval(() => {
    if (currentStepIndex.value < totalSteps.value - 1) {
      currentStepIndex.value++
      emitStepChange()
    } else {
      // 播放完成，停止
      handlePlayPause()
    }
  }, interval)
}

/**
 * 停止播放
 */
const stopPlayback = () => {
  if (playbackTimer !== null) {
    clearInterval(playbackTimer)
    playbackTimer = null
  }
}

/**
 * 上一步
 */
const handlePrevious = () => {
  if (canGoPrevious.value) {
    currentStepIndex.value--
    emitStepChange()
  }
}

/**
 * 下一步
 */
const handleNext = () => {
  if (canGoNext.value) {
    currentStepIndex.value++
    emitStepChange()
  }
}

/**
 * 重置
 */
const handleReset = () => {
  stopPlayback()
  isPlaying.value = false
  currentStepIndex.value = 0
  emitStepChange()
  emit('reset')
}

/**
 * 跳到结尾
 */
const handleEnd = () => {
  if (hasSteps.value) {
    currentStepIndex.value = totalSteps.value - 1
    emitStepChange()
  }
}

/**
 * 滑块变化
 */
const handleSliderChange = (value: number) => {
  currentStepIndex.value = value
  emitStepChange()
}

/**
 * 发送步骤变化事件
 */
const emitStepChange = () => {
  if (hasSteps.value && props.steps) {
    const step = props.steps[currentStepIndex.value]
    if (step) {
      emit('stepChange', currentStepIndex.value, step)
    }
  }
}

/**
 * 显示选项变化
 */
const handleDisplayChange = () => {
  emit('displayChange', {
    showOpenList: showOpenList.value,
    showClosedList: showClosedList.value,
    showPath: showPath.value
  })
}

/**
 * 热力图开关变化
 */
const handleHeatmapChange = () => {
  emit('heatmapChange', showHeatmap.value)
}

/**
 * 热力图强度变化
 */
const handleIntensityChange = (value: number) => {
  emit('intensityChange', value / 100) // 转换为0-1范围
}

/**
 * 格式化步骤提示
 */
const formatStepTooltip = (value: number) => {
  return `步骤 ${value + 1}`
}

/**
 * 格式化强度提示
 */
const formatIntensityTooltip = (value: number) => {
  return `${value}%`
}

// 监听播放速度变化
watch(playbackSpeed, () => {
  if (isPlaying.value) {
    // 重新启动播放以应用新速度
    stopPlayback()
    startPlayback()
  }
})
</script>

<style scoped>
.card-header {
  font-weight: 600;
  font-size: 16px;
}

.playback-controls {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.control-buttons {
  display: flex;
  justify-content: center;
}

.progress-section {
  padding: 0 8px;
}

.step-info {
  text-align: center;
  font-size: 13px;
  color: #606266;
  margin-top: 8px;
}

.speed-control {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.control-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #606266;
}

.display-options {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.heatmap-control {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px;
  background-color: #fef0f0;
  border-radius: 4px;
  border: 1px dashed #f56c6c;
}

.algorithm-explanation {
  margin-top: 8px;
}

.algorithm-explanation :deep(.el-alert) {
  padding: 8px 12px;
}

.algorithm-explanation :deep(.el-alert__title) {
  font-size: 13px;
  line-height: 1.5;
}
</style>
