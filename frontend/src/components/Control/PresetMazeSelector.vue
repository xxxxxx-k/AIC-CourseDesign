<template>
  <el-card class="preset-maze-card">
    <template #header>
      <div class="card-header">
        <span>📚 预设迷宫库</span>
      </div>
    </template>
    
    <div class="preset-list">
      <div 
        v-for="maze in presetMazes" 
        :key="maze.id"
        class="preset-item"
        :class="{ active: selectedId === maze.id }"
        @click="selectMaze(maze)"
      >
        <div class="preset-info">
          <div class="preset-name">{{ maze.name }}</div>
          <div class="preset-desc">{{ maze.description }}</div>
        </div>
        <el-tag 
          :type="getDifficultyType(maze.difficulty)" 
          size="small"
        >
          {{ getDifficultyLabel(maze.difficulty) }}
        </el-tag>
      </div>
    </div>
    
    <div class="preset-actions">
      <el-button 
        type="primary" 
        :disabled="!selectedId"
        @click="loadSelectedMaze"
        style="width: 100%"
      >
        <el-icon><Upload /></el-icon>
        加载选中迷宫
      </el-button>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Upload } from '@element-plus/icons-vue'
import { presetMazes, cloneMazeConfig, type PresetMaze } from '@/data/presetMazes'
import type { MazeConfig } from '@/types'

const emit = defineEmits<{
  (e: 'load', config: MazeConfig): void
}>()

const selectedId = ref<string | null>(null)

const selectMaze = (maze: PresetMaze) => {
  selectedId.value = maze.id
}

const loadSelectedMaze = () => {
  const maze = presetMazes.find(m => m.id === selectedId.value)
  if (maze) {
    emit('load', cloneMazeConfig(maze.config))
  }
}

const getDifficultyType = (difficulty: string) => {
  const types: Record<string, string> = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  }
  return types[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty: string) => {
  const labels: Record<string, string> = {
    easy: '简单',
    medium: '中等',
    hard: '困难'
  }
  return labels[difficulty] || difficulty
}
</script>

<style scoped>
.preset-maze-card {
  margin-top: 16px;
}

.preset-list {
  max-height: 300px;
  overflow-y: auto;
}

.preset-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 6px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.preset-item:hover {
  background: var(--el-fill-color-light);
  border-color: var(--el-color-primary-light-5);
}

.preset-item.active {
  background: var(--el-color-primary-light-9);
  border-color: var(--el-color-primary);
}

.preset-info {
  flex: 1;
  min-width: 0;
}

.preset-name {
  font-weight: 500;
  font-size: 14px;
  margin-bottom: 2px;
}

.preset-desc {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.preset-actions {
  margin-top: 12px;
}
</style>
