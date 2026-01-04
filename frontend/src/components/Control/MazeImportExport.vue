<template>
  <el-card class="import-export-card">
    <template #header>
      <div class="card-header">
        <span>💾 导入/导出</span>
      </div>
    </template>
    
    <div class="actions">
      <el-button @click="exportMaze" :disabled="!maze" class="action-btn">
        <el-icon><Download /></el-icon>
        导出迷宫 (JSON)
      </el-button>
      
      <el-button @click="triggerImport" class="action-btn">
        <el-icon><Upload /></el-icon>
        导入迷宫 (JSON)
      </el-button>
      
      <input 
        ref="fileInput"
        type="file" 
        accept=".json"
        @change="handleFileSelect"
        style="display: none"
      />
    </div>
    
    <el-divider />
    
    <div class="quick-actions">
      <el-button size="small" @click="copyToClipboard" :disabled="!maze">
        📋 复制到剪贴板
      </el-button>
      <el-button size="small" @click="pasteFromClipboard">
        📥 从剪贴板粘贴
      </el-button>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Download, Upload } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import type { MazeConfig } from '@/types'

const props = defineProps<{
  maze?: MazeConfig
}>()

const emit = defineEmits<{
  (e: 'import', config: MazeConfig): void
}>()

const fileInput = ref<HTMLInputElement>()

/**
 * 导出迷宫为JSON文件
 */
const exportMaze = () => {
  if (!props.maze) {
    ElMessage.warning('没有迷宫可导出')
    return
  }
  
  const data = JSON.stringify(props.maze, null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  
  const link = document.createElement('a')
  link.href = url
  link.download = `maze_${props.maze.rows}x${props.maze.cols}_${Date.now()}.json`
  link.click()
  
  URL.revokeObjectURL(url)
  ElMessage.success('迷宫已导出')
}

/**
 * 触发文件选择
 */
const triggerImport = () => {
  fileInput.value?.click()
}

/**
 * 处理文件选择
 */
const handleFileSelect = async (e: Event) => {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0]
  
  if (!file) return
  
  try {
    const text = await file.text()
    const config = JSON.parse(text) as MazeConfig
    
    // 验证配置
    if (!validateMazeConfig(config)) {
      ElMessage.error('无效的迷宫配置文件')
      return
    }
    
    emit('import', config)
    ElMessage.success('迷宫导入成功')
  } catch (error) {
    ElMessage.error('文件解析失败，请确保是有效的JSON文件')
    console.error('Import error:', error)
  }
  
  // 重置文件输入
  target.value = ''
}

/**
 * 复制到剪贴板
 */
const copyToClipboard = async () => {
  if (!props.maze) {
    ElMessage.warning('没有迷宫可复制')
    return
  }
  
  try {
    const data = JSON.stringify(props.maze, null, 2)
    await navigator.clipboard.writeText(data)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
    console.error('Copy error:', error)
  }
}

/**
 * 从剪贴板粘贴
 */
const pasteFromClipboard = async () => {
  try {
    const text = await navigator.clipboard.readText()
    const config = JSON.parse(text) as MazeConfig
    
    if (!validateMazeConfig(config)) {
      ElMessage.error('剪贴板内容不是有效的迷宫配置')
      return
    }
    
    emit('import', config)
    ElMessage.success('迷宫粘贴成功')
  } catch (error) {
    ElMessage.error('粘贴失败，请确保剪贴板中包含有效的JSON数据')
    console.error('Paste error:', error)
  }
}

/**
 * 验证迷宫配置
 */
const validateMazeConfig = (config: any): config is MazeConfig => {
  if (!config || typeof config !== 'object') return false
  
  // 检查必要字段
  if (typeof config.rows !== 'number' || config.rows < 1) return false
  if (typeof config.cols !== 'number' || config.cols < 1) return false
  if (!Array.isArray(config.grid)) return false
  if (!config.start || typeof config.start.x !== 'number' || typeof config.start.y !== 'number') return false
  if (!config.end || typeof config.end.x !== 'number' || typeof config.end.y !== 'number') return false
  
  // 检查网格大小
  if (config.grid.length !== config.rows) return false
  for (const row of config.grid) {
    if (!Array.isArray(row) || row.length !== config.cols) return false
    for (const cell of row) {
      if (cell !== 0 && cell !== 1) return false
    }
  }
  
  // 检查起点终点在有效范围内
  if (config.start.x < 0 || config.start.x >= config.cols) return false
  if (config.start.y < 0 || config.start.y >= config.rows) return false
  if (config.end.x < 0 || config.end.x >= config.cols) return false
  if (config.end.y < 0 || config.end.y >= config.rows) return false
  
  // 检查起点终点不是墙壁
  if (config.grid[config.start.y][config.start.x] === 1) return false
  if (config.grid[config.end.y][config.end.x] === 1) return false
  
  return true
}
</script>

<style scoped>
.import-export-card {
  margin-top: 16px;
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.action-btn {
  width: 100%;
  justify-content: center;
}

.quick-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.quick-actions .el-button {
  flex: 1;
  min-width: 120px;
}

:deep(.el-divider) {
  margin: 12px 0;
}
</style>
