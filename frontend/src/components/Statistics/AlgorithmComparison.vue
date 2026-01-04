<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>算法性能对比</span>
        <el-button type="primary" size="small" @click="handleCompare" :loading="comparing">
          <el-icon><TrendCharts /></el-icon>
          执行对比
        </el-button>
      </div>
    </template>

    <div class="comparison-content">
      <!-- 算法选择 -->
      <div class="algorithm-selection" v-if="!hasResults">
        <el-alert 
          title="对比说明" 
          type="info" 
          :closable="false"
          description="选择多种算法和启发式函数组合，对比它们在当前迷宫上的性能表现"
        />
        
        <div class="selection-group">
          <div class="group-title">启发式函数</div>
          <el-checkbox-group v-model="selectedHeuristics">
            <el-checkbox value="manhattan">曼哈顿距离</el-checkbox>
            <el-checkbox value="euclidean">欧几里得距离</el-checkbox>
            <el-checkbox value="chebyshev">切比雪夫距离</el-checkbox>
            <el-checkbox value="diagonal">对角线距离</el-checkbox>
          </el-checkbox-group>
        </div>

        <div class="selection-group">
          <div class="group-title">算法类型</div>
          <el-checkbox-group v-model="selectedAlgorithms">
            <el-checkbox value="astar">A*算法</el-checkbox>
            <el-checkbox value="bidirectional-astar">双向A*</el-checkbox>
            <el-checkbox value="weighted-astar">加权A* (1.5倍启发值)</el-checkbox>
          </el-checkbox-group>
        </div>
      </div>

      <!-- 对比结果图表 -->
      <div class="charts-container" v-if="hasResults">
        <!-- 算法总结 -->
        <el-alert type="success" :closable="false" style="margin-bottom: 16px;">
          <template #title>
            <div class="summary-title">📊 对比总结</div>
          </template>
          <div class="algorithm-summary">
            <p><strong>A*算法：</strong>经典启发式搜索，使用 f(n) = g(n) + h(n)，保证找到最优路径。适合中小型迷宫。</p>
            <p><strong>双向A*：</strong>同时从起点和终点搜索，相遇时停止。扩展节点数通常减少50%以上，适合大型迷宫。</p>
            <p><strong>加权A*：</strong>使用 f(n) = g(n) + w·h(n) (w>1)，加快搜索速度但可能牺牲最优性。适合对实时性要求高的场景。</p>
            <p v-if="bestAlgorithm" class="best-result">
              <el-icon><TrophyBase /></el-icon>
              <strong>本次最优：</strong>{{ bestAlgorithm.name }} 
              (扩展节点: {{ bestAlgorithm.expanded }}, 
              耗时: {{ (bestAlgorithm.time * 1000).toFixed(2) }}ms)
            </p>
          </div>
        </el-alert>

        <div class="chart-item">
          <div class="chart-title">扩展节点数对比</div>
          <div ref="expandedNodesChart" class="chart"></div>
        </div>

        <div class="chart-item">
          <div class="chart-title">执行时间对比</div>
          <div ref="executionTimeChart" class="chart"></div>
        </div>

        <div class="chart-item">
          <div class="chart-title">性能综合对比</div>
          <div ref="radarChart" class="chart"></div>
        </div>

        <el-button type="info" size="small" @click="handleReset" style="margin-top: 16px;">
          <el-icon><RefreshLeft /></el-icon>
          重新对比
        </el-button>
      </div>

      <!-- 详细数据表格 -->
      <div class="results-table" v-if="hasResults">
        <el-divider content-position="left">详细数据</el-divider>
        <el-table :data="tableData" border size="small">
          <el-table-column prop="algorithm_name" label="算法" min-width="150" />
          <el-table-column prop="path_length" label="路径长度" width="100" align="center" />
          <el-table-column prop="expanded_nodes" label="扩展节点" width="100" align="center" />
          <el-table-column prop="generated_nodes" label="生成节点" width="100" align="center" />
          <el-table-column label="执行时间" width="120" align="center">
            <template #default="{ row }">
              {{ (row.execution_time * 1000).toFixed(2) }} ms
            </template>
          </el-table-column>
          <el-table-column label="状态" width="80" align="center">
            <template #default="{ row }">
              <el-tag :type="row.success ? 'success' : 'danger'" size="small">
                {{ row.success ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { TrendCharts, RefreshLeft, TrophyBase } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import { solverApi } from '@/api'
import type { MazeConfig } from '@/types'

interface Props {
  maze?: MazeConfig
}

const props = defineProps<Props>()

interface ComparisonResultItem {
  algorithm: string
  heuristic: string
  result: {
    success: boolean
    path_length: number
    expanded_nodes: number
    generated_nodes: number
    execution_time: number
  }
}

// 获取算法显示名称
const getAlgorithmName = (item: ComparisonResultItem) => {
  const algoNames: Record<string, string> = {
    'astar': 'A*',
    'bidirectional-astar': '双向A*',
    'weighted-astar': '加权A*',
    'theta-star': 'Theta*',
    'jps': 'JPS'
  }
  const heuristicNames: Record<string, string> = {
    'manhattan': 'Manhattan',
    'euclidean': 'Euclidean',
    'chebyshev': 'Chebyshev',
    'diagonal': 'Diagonal'
  }
  return `${algoNames[item.algorithm] || item.algorithm} (${heuristicNames[item.heuristic] || item.heuristic})`
}

// 状态
const comparing = ref(false)
const selectedHeuristics = ref(['manhattan', 'euclidean'])
const selectedAlgorithms = ref(['astar', 'bidirectional-astar'])
const comparisonResults = ref<ComparisonResultItem[]>([])

// 图表实例
const expandedNodesChart = ref<HTMLDivElement>()
const executionTimeChart = ref<HTMLDivElement>()
const radarChart = ref<HTMLDivElement>()

let expandedNodesChartInstance: ECharts | null = null
let executionTimeChartInstance: ECharts | null = null
let radarChartInstance: ECharts | null = null

// 计算属性
const hasResults = computed(() => comparisonResults.value.length > 0)

// 表格数据：将嵌套结构展平
const tableData = computed(() => {
  return comparisonResults.value.map(item => ({
    algorithm_name: getAlgorithmName(item),
    success: item.result.success,
    path_length: item.result.path_length,
    expanded_nodes: item.result.expanded_nodes,
    generated_nodes: item.result.generated_nodes,
    execution_time: item.result.execution_time
  }))
})

// 最优算法
const bestAlgorithm = computed(() => {
  if (comparisonResults.value.length === 0) return null
  
  // 找到成功的结果
  const successResults = comparisonResults.value.filter(r => r.result.success)
  if (successResults.length === 0) return null
  
  // 根据扩展节点数排序，相同时比较时间
  const sorted = [...successResults].sort((a, b) => {
    const expandedDiff = a.result.expanded_nodes - b.result.expanded_nodes
    if (expandedDiff !== 0) return expandedDiff
    return a.result.execution_time - b.result.execution_time
  })
  
  const best = sorted[0]
  return {
    name: getAlgorithmName(best),
    expanded: best.result.expanded_nodes,
    time: best.result.execution_time
  }
})

/**
 * 销毁所有图表实例
 */
const disposeCharts = () => {
  if (expandedNodesChartInstance) {
    expandedNodesChartInstance.dispose()
    expandedNodesChartInstance = null
  }
  if (executionTimeChartInstance) {
    executionTimeChartInstance.dispose()
    executionTimeChartInstance = null
  }
  if (radarChartInstance) {
    radarChartInstance.dispose()
    radarChartInstance = null
  }
}

/**
 * 执行算法对比
 */
const handleCompare = async () => {
  if (!props.maze) {
    ElMessage.warning('请先生成迷宫')
    return
  }

  if (selectedHeuristics.value.length === 0) {
    ElMessage.warning('请至少选择一种启发式函数')
    return
  }

  if (selectedAlgorithms.value.length === 0) {
    ElMessage.warning('请至少选择一种算法')
    return
  }

  comparing.value = true

  try {
    // 构建算法配置列表
    const algorithms: any[] = []
    for (const algo of selectedAlgorithms.value) {
      for (const heuristic of selectedHeuristics.value) {
        algorithms.push({
          algorithm: algo,
          heuristic: heuristic,
          weight: 1.0,
          allow_diagonal: false
        })
      }
    }

    // 调用对比API
    const results = await solverApi.compare({
      maze: props.maze,
      algorithms: algorithms
    })

    comparisonResults.value = results

    // 等待DOM更新后渲染图表
    await nextTick()
    renderCharts()

    ElMessage.success(`对比完成！共测试 ${results.length} 种配置`)
  } catch (error: any) {
    ElMessage.error(`对比失败: ${error.message || '未知错误'}`)
    console.error('算法对比失败:', error)
  } finally {
    comparing.value = false
  }
}

/**
 * 渲染所有图表
 */
const renderCharts = () => {
  renderExpandedNodesChart()
  renderExecutionTimeChart()
  renderRadarChart()
}

/**
 * 渲染扩展节点数柱状图
 */
const renderExpandedNodesChart = () => {
  if (!expandedNodesChart.value) return

  if (!expandedNodesChartInstance) {
    expandedNodesChartInstance = echarts.init(expandedNodesChart.value)
  }

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: comparisonResults.value.map(r => getAlgorithmName(r)),
      axisLabel: {
        rotate: 45,
        fontSize: 11
      }
    },
    yAxis: {
      type: 'value',
      name: '节点数'
    },
    series: [
      {
        name: '扩展节点',
        type: 'bar',
        data: comparisonResults.value.map(r => r.result.expanded_nodes),
        itemStyle: {
          color: '#409EFF'
        },
        label: {
          show: true,
          position: 'top',
          fontSize: 11
        }
      }
    ]
  }

  expandedNodesChartInstance.setOption(option, { notMerge: true })
}

/**
 * 渲染执行时间柱状图
 */
const renderExecutionTimeChart = () => {
  if (!executionTimeChart.value) return

  if (!executionTimeChartInstance) {
    executionTimeChartInstance = echarts.init(executionTimeChart.value)
  }

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params: any) => {
        const data = params[0]
        return `${data.name}<br/>${data.seriesName}: ${(data.value * 1000).toFixed(2)} ms`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: comparisonResults.value.map(r => getAlgorithmName(r)),
      axisLabel: {
        rotate: 45,
        fontSize: 11
      }
    },
    yAxis: {
      type: 'value',
      name: '时间 (ms)',
      axisLabel: {
        formatter: (value: number) => (value * 1000).toFixed(2)
      }
    },
    series: [
      {
        name: '执行时间',
        type: 'bar',
        data: comparisonResults.value.map(r => r.result.execution_time),
        itemStyle: {
          color: '#67C23A'
        },
        label: {
          show: true,
          position: 'top',
          fontSize: 11,
          formatter: (params: any) => (params.value * 1000).toFixed(2)
        }
      }
    ]
  }

  executionTimeChartInstance.setOption(option, { notMerge: true })
}

/**
 * 渲染雷达图
 */
const renderRadarChart = () => {
  if (!radarChart.value) return

  if (!radarChartInstance) {
    radarChartInstance = echarts.init(radarChart.value)
  }

  // 归一化数据，确保最大值不为0以避免ECharts警告
  const maxExpanded = Math.max(1, ...comparisonResults.value.map(r => r.result.expanded_nodes))
  const maxGenerated = Math.max(1, ...comparisonResults.value.map(r => r.result.generated_nodes))
  const maxTime = Math.max(0.001, ...comparisonResults.value.map(r => r.result.execution_time))

  const option = {
    tooltip: {
      trigger: 'item'
    },
    legend: {
      bottom: 10,
      data: comparisonResults.value.map(r => getAlgorithmName(r)),
      type: 'scroll',
      textStyle: {
        fontSize: 11
      }
    },
    radar: {
      indicator: [
        { name: '扩展节点', max: maxExpanded },
        { name: '生成节点', max: maxGenerated },
        { name: '执行时间', max: maxTime }
      ],
      radius: '60%'
    },
    series: [
      {
        type: 'radar',
        data: comparisonResults.value.map(r => ({
          name: getAlgorithmName(r),
          value: [r.result.expanded_nodes, r.result.generated_nodes, r.result.execution_time]
        }))
      }
    ]
  }

  radarChartInstance.setOption(option, { notMerge: true })
}

/**
 * 重置对比
 */
const handleReset = () => {
  // 先销毁图表实例
  disposeCharts()
  // 清空数据
  comparisonResults.value = []
  selectedHeuristics.value = ['manhattan', 'euclidean']
  selectedAlgorithms.value = ['astar', 'bidirectional-astar']
}

/**
 * 窗口大小变化时重新调整图表
 */
const handleResize = () => {
  expandedNodesChartInstance?.resize()
  executionTimeChartInstance?.resize()
  radarChartInstance?.resize()
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  disposeCharts()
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

.comparison-content {
  min-height: 300px;
}

.algorithm-selection {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.selection-group {
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.group-title {
  font-weight: 600;
  margin-bottom: 8px;
  color: #606266;
}

.charts-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chart-item {
  display: flex;
  flex-direction: column;
}

.chart-title {
  font-weight: 600;
  margin-bottom: 8px;
  color: #303133;
  font-size: 14px;
}

.chart {
  width: 100%;
  height: 300px;
}

.results-table {
  margin-top: 20px;
}

.summary-title {
  font-size: 16px;
  font-weight: 600;
}

.algorithm-summary {
  font-size: 13px;
  line-height: 1.8;
}

.algorithm-summary p {
  margin: 8px 0;
}

.algorithm-summary strong {
  color: #409EFF;
}

.best-result {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #67C23A;
  color: #67C23A;
  display: flex;
  align-items: center;
  gap: 8px;
}

.best-result .el-icon {
  font-size: 18px;
}
</style>
