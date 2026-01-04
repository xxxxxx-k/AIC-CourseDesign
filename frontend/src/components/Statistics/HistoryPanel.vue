<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>📜 历史记录</span>
        <div class="header-actions">
          <el-button type="danger" size="small" plain @click="handleClearAll" :disabled="records.length === 0">
            <el-icon><Delete /></el-icon>
            清空
          </el-button>
        </div>
      </div>
    </template>

    <div class="history-content">
      <!-- 统计信息 -->
      <div v-if="statistics" class="statistics-section">
        <el-alert type="info" :closable="false">
          <template #title>
            <div class="stats-title">📊 整体统计</div>
          </template>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-label">运行次数</div>
              <div class="stat-value">{{ statistics.totalRuns }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">成功率</div>
              <div class="stat-value">{{ statistics.successRate }}%</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">平均路径长度</div>
              <div class="stat-value">{{ statistics.avgPathLength }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">平均扩展节点</div>
              <div class="stat-value">{{ statistics.avgExpandedNodes }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">平均耗时</div>
              <div class="stat-value">{{ statistics.avgExecutionTime }}ms</div>
            </div>
          </div>
        </el-alert>
      </div>

      <!-- 历史记录列表 -->
      <div v-if="records.length > 0" class="records-section">
        <el-timeline>
          <el-timeline-item
            v-for="record in records"
            :key="record.id"
            :timestamp="formatTime(record.timestamp)"
            placement="top"
          >
            <el-card class="record-card" shadow="hover">
              <div class="record-header">
                <el-tag :type="record.result.success ? 'success' : 'danger'" size="small">
                  {{ record.result.success ? '成功' : '失败' }}
                </el-tag>
                <div class="record-info">
                  <span class="algo-name">{{ getAlgorithmName(record.algorithm) }}</span>
                  <span class="separator">•</span>
                  <span class="heuristic-name">{{ getHeuristicName(record.heuristic) }}</span>
                  <span class="separator">•</span>
                  <span class="maze-size">{{ record.mazeSize }}</span>
                </div>
              </div>
              <div class="record-stats">
                <div class="stat">
                  <span class="label">路径长度:</span>
                  <span class="value">{{ record.result.path_length }}</span>
                </div>
                <div class="stat">
                  <span class="label">扩展节点:</span>
                  <span class="value">{{ record.result.expanded_nodes }}</span>
                </div>
                <div class="stat">
                  <span class="label">执行时间:</span>
                  <span class="value">{{ (record.result.execution_time * 1000).toFixed(2) }}ms</span>
                </div>
              </div>
              <div class="record-actions">
                <el-button type="primary" size="small" text @click="handleReload(record)">
                  <el-icon><RefreshRight /></el-icon>
                  重新加载
                </el-button>
                <el-button type="danger" size="small" text @click="handleDelete(record.id)">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </div>

      <!-- 空状态 -->
      <el-empty v-else description="暂无历史记录" :image-size="120" />
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, RefreshRight } from '@element-plus/icons-vue'
import { historyService, type HistoryRecord } from '@/services/historyService'
import type { MazeConfig } from '@/types'

interface Emits {
  (e: 'reload', config: MazeConfig, algorithm: string, heuristic: string): void
}

const emit = defineEmits<Emits>()

const records = ref<HistoryRecord[]>([])

const statistics = computed(() => historyService.getStatistics())

/**
 * 加载历史记录
 */
const loadRecords = () => {
  records.value = historyService.getAllRecords()
  console.log('[HistoryPanel] 已加载历史记录数:', records.value.length)
}

/**
 * 格式化时间
 */
const formatTime = (timestamp: number) => {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now.getTime() - date.getTime()

  // 1分钟内
  if (diff < 60000) {
    return '刚刚'
  }
  // 1小时内
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  }
  // 今天
  if (date.toDateString() === now.toDateString()) {
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  // 其他
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * 获取算法名称
 */
const getAlgorithmName = (algo: string) => {
  const names: Record<string, string> = {
    'astar': 'A*',
    'bidirectional-astar': '双向A*',
    'weighted-astar': '加权A*',
    'theta-star': 'Theta*',
    'jps': 'JPS'
  }
  return names[algo] || algo
}

/**
 * 获取启发式函数名称
 */
const getHeuristicName = (heuristic: string) => {
  const names: Record<string, string> = {
    'manhattan': '曼哈顿',
    'euclidean': '欧几里得',
    'chebyshev': '切比雪夫',
    'diagonal': '对角线'
  }
  return names[heuristic] || heuristic
}

/**
 * 重新加载配置
 */
const handleReload = (record: HistoryRecord) => {
  if (!record.mazeConfig) {
    ElMessage.warning('该记录未保存迷宫配置')
    return
  }
  emit('reload', record.mazeConfig, record.algorithm, record.heuristic)
  ElMessage.success('已加载历史配置')
}

/**
 * 删除记录
 */
const handleDelete = (id: string) => {
  historyService.deleteRecord(id)
  loadRecords()
  ElMessage.success('已删除')
}

/**
 * 清空所有记录
 */
const handleClearAll = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有历史记录吗？此操作不可恢复。',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    historyService.clearAllRecords()
    loadRecords()
    ElMessage.success('已清空所有记录')
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  console.log('[HistoryPanel] 组件已挂载')
  loadRecords()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 16px;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.history-content {
  max-height: 600px;
  overflow-y: auto;
}

.statistics-section {
  margin-bottom: 20px;
}

.stats-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-top: 12px;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
  color: #409EFF;
}

.records-section {
  margin-top: 16px;
}

.record-card {
  margin-bottom: 8px;
}

.record-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.record-info {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.algo-name {
  font-weight: 600;
  color: #409EFF;
}

.separator {
  color: #DCDFE6;
}

.heuristic-name, .maze-size {
  color: #606266;
}

.record-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 12px;
  padding: 8px 0;
  border-top: 1px dashed #EBEEF5;
  border-bottom: 1px dashed #EBEEF5;
}

.stat {
  font-size: 13px;
}

.stat .label {
  color: #909399;
  margin-right: 4px;
}

.stat .value {
  color: #303133;
  font-weight: 600;
}

.record-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}
</style>
