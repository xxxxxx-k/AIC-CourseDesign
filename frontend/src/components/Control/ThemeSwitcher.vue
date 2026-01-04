<template>
  <el-popover
    placement="bottom"
    :width="280"
    trigger="click"
  >
    <template #reference>
      <el-button :icon="isDark ? Moon : Sunny" circle />
    </template>
    
    <div class="theme-switcher">
      <div class="theme-section">
        <div class="section-title">主题模式</div>
        <el-radio-group v-model="currentMode" @change="handleModeChange" size="small">
          <el-radio-button label="light">
            <el-icon><Sunny /></el-icon> 浅色
          </el-radio-button>
          <el-radio-button label="dark">
            <el-icon><Moon /></el-icon> 深色
          </el-radio-button>
          <el-radio-button label="auto">
            <el-icon><Monitor /></el-icon> 自动
          </el-radio-button>
        </el-radio-group>
      </div>
      
      <el-divider />
      
      <div class="theme-section">
        <div class="section-title">预设主题</div>
        <div class="preset-themes">
          <div 
            v-for="preset in presets" 
            :key="preset.id"
            class="preset-item"
            :class="{ active: currentPreset === preset.id }"
            @click="handlePresetChange(preset.id)"
          >
            <div class="preset-preview" :style="preset.style"></div>
            <span>{{ preset.name }}</span>
          </div>
        </div>
      </div>
      
      <el-divider />
      
      <div class="theme-section">
        <div class="section-title">迷宫颜色</div>
        <div class="color-items">
          <div class="color-item" v-for="color in mazeColors" :key="color.key">
            <span>{{ color.label }}</span>
            <el-color-picker 
              v-model="color.value" 
              size="small"
              @change="(val) => handleColorChange(color.key, val)"
            />
          </div>
        </div>
      </div>
      
      <el-divider />
      
      <el-button size="small" @click="resetTheme" style="width: 100%;">
        重置为默认
      </el-button>
    </div>
  </el-popover>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Sunny, Moon, Monitor } from '@element-plus/icons-vue'
import { themeService, type ThemeMode, type ThemeColors } from '@/services/theme'

const currentMode = ref<ThemeMode>(themeService.getMode())
const currentPreset = ref<string>('light')
const colors = ref<ThemeColors>(themeService.getColors())

const isDark = computed(() => {
  if (currentMode.value === 'auto') {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
  }
  return currentMode.value === 'dark'
})

const presets = [
  { 
    id: 'light', 
    name: '默认浅色',
    style: { background: 'linear-gradient(135deg, #fff 50%, #2c3e50 50%)' }
  },
  { 
    id: 'dark', 
    name: '默认深色',
    style: { background: 'linear-gradient(135deg, #2d2d44 50%, #1a1a2e 50%)' }
  },
  { 
    id: 'ocean', 
    name: '海洋蓝',
    style: { background: 'linear-gradient(135deg, #e8f4f8 50%, #1e3a5f 50%)' }
  },
  { 
    id: 'forest', 
    name: '森林绿',
    style: { background: 'linear-gradient(135deg, #f0f4e8 50%, #2d5a27 50%)' }
  }
]

const mazeColors = ref([
  { key: 'wall', label: '墙壁', value: colors.value.wall },
  { key: 'path', label: '通道', value: colors.value.path },
  { key: 'start', label: '起点', value: colors.value.start },
  { key: 'end', label: '终点', value: colors.value.end },
  { key: 'openList', label: '开放列表', value: colors.value.openList },
  { key: 'closedList', label: '关闭列表', value: colors.value.closedList },
  { key: 'finalPath', label: '最终路径', value: colors.value.finalPath }
])

const handleModeChange = (mode: ThemeMode) => {
  themeService.setMode(mode)
}

const handlePresetChange = (preset: string) => {
  currentPreset.value = preset
  themeService.setPresetTheme(preset as any)
}

const handleColorChange = (key: string, value: string | null) => {
  if (value) {
    themeService.setCustomColor(key as keyof ThemeColors, value)
  }
}

const resetTheme = () => {
  themeService.resetToDefault()
  currentMode.value = 'light'
  currentPreset.value = 'light'
  updateColorValues()
}

const updateColorValues = () => {
  const newColors = themeService.getColors()
  mazeColors.value.forEach(item => {
    item.value = newColors[item.key as keyof ThemeColors]
  })
}

const themeChangeHandler = (newColors: ThemeColors) => {
  colors.value = newColors
  updateColorValues()
}

onMounted(() => {
  themeService.onThemeChange(themeChangeHandler)
})

onUnmounted(() => {
  themeService.removeListener(themeChangeHandler)
})

// 暴露给父组件
const emit = defineEmits<{
  (e: 'theme-change', colors: ThemeColors): void
}>()
</script>

<style scoped>
.theme-switcher {
  padding: 8px 0;
}

.theme-section {
  margin-bottom: 8px;
}

.section-title {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
}

.preset-themes {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.preset-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px;
  border: 2px solid transparent;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.preset-item:hover {
  background: var(--el-fill-color-light);
}

.preset-item.active {
  border-color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
}

.preset-preview {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  margin-bottom: 4px;
  border: 1px solid var(--el-border-color);
}

.preset-item span {
  font-size: 12px;
}

.color-items {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.color-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

:deep(.el-divider) {
  margin: 12px 0;
}
</style>
