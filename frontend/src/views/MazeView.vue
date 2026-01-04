<template>
  <div class="maze-view">
    <div class="control-panel">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>迷宫配置</span>
          </div>
        </template>
        <el-form label-width="100px">
          <el-form-item label="迷宫尺寸">
            <el-col :span="11">
              <el-input-number v-model="rows" :min="5" :max="50" placeholder="行数" style="width: 100%" />
            </el-col>
            <el-col :span="2" class="text-center">×</el-col>
            <el-col :span="11">
              <el-input-number v-model="cols" :min="5" :max="50" placeholder="列数" style="width: 100%" />
            </el-col>
          </el-form-item>
          <el-form-item label="障碍密度">
            <el-slider v-model="density" :min="0" :max="80" :format-tooltip="(val: number) => `${val}%`" />
          </el-form-item>
          <el-form-item label="生成算法">
            <el-select v-model="mazeAlgorithm" placeholder="选择算法" style="width: 100%">
              <el-option label="随机障碍 (Random)" value="random" />
              <el-option label="深度优先 (DFS)" value="dfs" />
              <el-option label="Prim算法" value="prim" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="generateMaze" :loading="generating" style="width: 100%">
              <el-icon><Refresh /></el-icon>
              生成迷宫
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 手绘迷宫控制面板 -->
      <el-card style="margin-top: 16px;">
        <template #header>
          <div class="card-header">
            <span>🎨 手绘迷宫</span>
          </div>
        </template>
        <el-form label-width="100px">
          <el-form-item label="编辑模式">
            <el-radio-group v-model="editMode" size="small" @change="handleEditModeChange">
              <el-radio-button value="none">
                <el-icon><View /></el-icon> 查看
              </el-radio-button>
              <el-radio-button value="wall">
                <el-icon><Plus /></el-icon> 画墙
              </el-radio-button>
              <el-radio-button value="erase">
                <el-icon><Delete /></el-icon> 擦除
              </el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="移动点">
            <el-radio-group v-model="editMode" size="small" @change="handleEditModeChange">
              <el-radio-button value="start">
                <span style="color: #67C23A;">◆</span> 起点
              </el-radio-button>
              <el-radio-button value="end">
                <span style="color: #F56C6C;">◆</span> 终点
              </el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="快捷操作">
            <el-button-group style="width: 100%;">
              <el-button @click="clearAllWalls" :disabled="!mazeConfig" size="small">
                清空墙壁
              </el-button>
              <el-button @click="fillAllWalls" :disabled="!mazeConfig" size="small">
                填充墙壁
              </el-button>
            </el-button-group>
          </el-form-item>
          <el-form-item>
            <el-alert 
              v-if="editMode !== 'none'" 
              :title="editModeHint" 
              type="info" 
              :closable="false"
              show-icon
            />
          </el-form-item>
        </el-form>
      </el-card>

      <el-card style="margin-top: 16px;">
        <template #header>
          <div class="card-header">
            <span>算法配置</span>
          </div>
        </template>
        <el-form label-width="100px">
          <el-form-item label="求解模式">
            <el-radio-group v-model="solveMode" size="small" style="width: 100%">
              <el-radio-button value="realtime">实时求解</el-radio-button>
              <el-radio-button value="playback">动画回放</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="求解算法">
            <el-select v-model="algorithm" placeholder="选择算法" style="width: 100%">
              <el-option label="A*算法" value="astar" />
              <el-option label="双向A*" value="bidirectional-astar" />
              <el-option label="加权A*" value="weighted-astar" />
            </el-select>
          </el-form-item>
          <el-form-item label="启发函数">
            <el-select v-model="heuristic" placeholder="选择启发函数" style="width: 100%">
              <el-option label="曼哈顿距离" value="manhattan" />
              <el-option label="欧几里得距离" value="euclidean" />
              <el-option label="切比雪夫距离" value="chebyshev" />
              <el-option label="对角线距离" value="diagonal" />
            </el-select>
          </el-form-item>
          <el-form-item label="求解进度" v-if="solving && solveMode === 'realtime'">
            <el-progress :percentage="progress" :status="progress === 100 ? 'success' : undefined" />
            <div class="progress-text">{{ progressMessage }}</div>
          </el-form-item>
          <el-form-item>
            <el-button type="success" @click="solveMaze" :loading="solving" :disabled="!mazeConfig" style="width: 100%">
              <el-icon><CaretRight /></el-icon>
              开始求解
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 播放控制面板 -->
      <PlaybackControl 
        v-if="solveMode === 'playback'"
        style="margin-top: 16px;"
        :steps="searchSteps"
        :is-active="true"
        @step-change="handleStepChange"
        @display-change="handleDisplayChange"
        @heatmap-change="handleHeatmapChange"
        @intensity-change="handleIntensityChange"
        @reset="handlePlaybackReset"
      />
      
      <!-- 预设迷宫库 -->
      <PresetMazeSelector @load="handleLoadPreset" />
      
      <!-- 导入导出 -->
      <MazeImportExport :maze="mazeConfig" @import="handleImportMaze" />
    </div>

    <div class="maze-canvas-container">
      <el-card>
        <div class="canvas-wrapper">
          <canvas ref="canvasRef" class="maze-canvas"></canvas>
        </div>
      </el-card>
    </div>

    <div class="statistics-panel">
      <!-- 主题切换器 -->
      <div class="theme-header">
        <span class="panel-title">控制面板</span>
        <ThemeSwitcher @theme-change="handleThemeChange" />
      </div>
      
      <el-tabs v-model="activeTab">
        <el-tab-pane label="统计信息" name="stats">
          <el-card shadow="never">
            <div v-if="result" class="stats">
              <el-descriptions :column="1" border size="small">
                <el-descriptions-item label="状态">
                  <el-tag :type="result.success ? 'success' : 'danger'">
                    {{ result.success ? '成功' : '失败' }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="路径长度">
                  {{ result.path_length }}
                </el-descriptions-item>
                <el-descriptions-item label="扩展节点">
                  {{ result.expanded_nodes }}
                </el-descriptions-item>
                <el-descriptions-item label="生成节点">
                  {{ result.generated_nodes }}
                </el-descriptions-item>
                <el-descriptions-item label="执行时间">
                  {{ (result.execution_time * 1000).toFixed(2) }} ms
                </el-descriptions-item>
              </el-descriptions>
            </div>
            <el-empty v-else description="暂无数据" :image-size="100" />
          </el-card>
        </el-tab-pane>

        <el-tab-pane label="算法对比" name="comparison">
          <AlgorithmComparison :maze="mazeConfig" />
        </el-tab-pane>

        <el-tab-pane label="历史记录" name="history">
          <HistoryPanel @reload="handleHistoryReload" />
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, CaretRight, View, Plus, Delete } from '@element-plus/icons-vue'
import { mazeApi, solverApi } from '@/api'
import type { MazeConfig, SearchResult } from '@/types'
import { WebSocketService, type SearchStep } from '@/services/websocket'
import { MazeRenderer, type EditMode } from '@/services/mazeRenderer'
import { themeService, type ThemeColors } from '@/services/theme'
import PlaybackControl from '@/components/Control/PlaybackControl.vue'
import AlgorithmComparison from '@/components/Statistics/AlgorithmComparison.vue'
import HistoryPanel from '@/components/Statistics/HistoryPanel.vue'
import ThemeSwitcher from '@/components/Control/ThemeSwitcher.vue'
import PresetMazeSelector from '@/components/Control/PresetMazeSelector.vue'
import MazeImportExport from '@/components/Control/MazeImportExport.vue'
import { historyService } from '@/services/historyService'

// 配置参数
const rows = ref(20)
const cols = ref(20)
const density = ref(30)
const algorithm = ref('astar')
const heuristic = ref('manhattan')
const mazeAlgorithm = ref('dfs')
const solveMode = ref<'realtime' | 'playback'>('realtime')
const activeTab = ref('stats')

// 手绘迷宫
const editMode = ref<EditMode>('none')
const editModeHint = computed(() => {
  const hints: Record<EditMode, string> = {
    none: '',
    wall: '点击或拖拽绘制墙壁',
    erase: '点击或拖拽擦除墙壁',
    start: '点击设置起点位置',
    end: '点击设置终点位置'
  }
  return hints[editMode.value]
})

// 状态
const generating = ref(false)
const solving = ref(false)
const canvasRef = ref<HTMLCanvasElement>()
const mazeConfig = ref<MazeConfig>()
const result = ref<SearchResult>()
const progress = ref(0)
const progressMessage = ref('')
const searchSteps = ref<SearchStep[]>([])

// 服务实例
let wsService: WebSocketService | null = null
let renderer: MazeRenderer | null = null

/**
 * 生成迷宫
 */
const generateMaze = async () => {
  generating.value = true
  result.value = undefined
  progress.value = 0
  searchSteps.value = []
  
  try {
    mazeConfig.value = await mazeApi.generate({
      rows: rows.value,
      cols: cols.value,
      obstacle_density: density.value / 100,
      algorithm: mazeAlgorithm.value
    })
    
    // 使用渲染器绘制迷宫
    if (renderer && mazeConfig.value) {
      renderer.setMaze(mazeConfig.value)
    }
    
    ElMessage.success(`迷宫生成成功 (${rows.value}×${cols.value})`)
  } catch (error: any) {
    ElMessage.error(`生成失败: ${error.message || '未知错误'}`)
    console.error('生成迷宫失败:', error)
  } finally {
    generating.value = false
  }
}

/**
 * 求解迷宫
 */
const solveMaze = async () => {
  if (!mazeConfig.value) {
    ElMessage.warning('请先生成迷宫')
    return
  }

  if (solveMode.value === 'realtime') {
    await solveRealtime()
  } else {
    await solvePlayback()
  }
}

/**
 * WebSocket实时求解
 */
const solveRealtime = async () => {
  if (!wsService || !wsService.isConnected) {
    ElMessage.error('WebSocket未连接，请刷新页面')
    return
  }
  
  solving.value = true
  result.value = undefined
  progress.value = 0
  progressMessage.value = '正在求解...'
  searchSteps.value = []
  
  // 重置渲染器
  if (renderer) {
    renderer.reset()
  }
  
  try {
    // 发送求解请求
    wsService.startSolve(mazeConfig.value, {
      algorithm: algorithm.value,
      heuristic: heuristic.value,
      weight: 1.0,
      allow_diagonal: false
    })
    
    ElMessage.info('开始实时求解...')
  } catch (error: any) {
    ElMessage.error(`求解失败: ${error.message || '未知错误'}`)
    solving.value = false
  }
}

/**
 * HTTP求解（用于动画回放）
 */
const solvePlayback = async () => {
  solving.value = true
  result.value = undefined
  searchSteps.value = []
  
  // 重置渲染器
  if (renderer) {
    renderer.reset()
  }
  
  try {
    ElMessage.info('正在求解...')
    
    const res = await solverApi.solve({
      maze: mazeConfig.value!,
      algorithm: {
        algorithm: algorithm.value as any,
        heuristic: heuristic.value as any,
        weight: 1.0,
        allow_diagonal: false
      },
      return_steps: true
    })
    
    result.value = res
    searchSteps.value = res.steps || []
    
    // 保存到历史记录
    if (mazeConfig.value) {
      historyService.saveRecord(
        mazeConfig.value,
        {
          algorithm: algorithm.value as any,
          heuristic: heuristic.value as any,
          weight: 1.0,
          allow_diagonal: false
        },
        res
      )
      console.log('[MazeView] 历史记录已保存:', res.path_length, '节点')
    }
    
    if (res.success) {
      ElMessage.success(`求解成功! 路径长度: ${res.path_length}`)
      // 切换到统计信息标签
      activeTab.value = 'stats'
    } else {
      ElMessage.warning(res.message || '未找到路径')
    }
  } catch (error: any) {
    ElMessage.error(`求解失败: ${error.message || '未知错误'}`)
    console.error('求解失败:', error)
  } finally {
    solving.value = false
  }
}

/**
 * 处理动画步骤变化
 */
const handleStepChange = (index: number, step: SearchStep) => {
  if (renderer) {
    renderer.updateSearchState(step.current_node, step.open_list, step.closed_list)
    
    // 如果有最终路径，也显示
    if (result.value && result.value.path) {
      renderer.showFinalPath(result.value.path)
    }
  }
}

/**
 * 处理显示选项变化
 */
const handleDisplayChange = (options: { showOpenList: boolean, showClosedList: boolean, showPath: boolean }) => {
  if (renderer) {
    renderer.setDisplayOptions(options)
  }
}

/**
 * 处理热力图开关变化
 */
const handleHeatmapChange = (show: boolean) => {
  if (renderer) {
    renderer.setShowHeatmap(show)
  }
}

/**
 * 处理热力图强度变化
 */
const handleIntensityChange = (intensity: number) => {
  if (renderer) {
    renderer.setHeatmapIntensity(intensity)
  }
}

/**
 * 重置播放
 */
const handlePlaybackReset = () => {
  if (renderer && mazeConfig.value) {
    renderer.setMaze(mazeConfig.value)
  }
}

/**
 * 处理编辑模式变化
 */
const handleEditModeChange = (mode: EditMode) => {
  if (renderer) {
    renderer.setEditMode(mode)
    
    // 编辑模式切换时清除搜索状态
    if (mode !== 'none') {
      result.value = undefined
      searchSteps.value = []
    }
  }
}

/**
 * 处理迷宫更改（手绘）
 */
const handleMazeChange = (newMaze: MazeConfig) => {
  mazeConfig.value = newMaze
  // 迷宫被修改后清除之前的搜索结果
  result.value = undefined
  searchSteps.value = []
}

/**
 * 清空所有墙壁
 */
const clearAllWalls = () => {
  if (renderer) {
    renderer.clearWalls()
    ElMessage.success('已清空所有墙壁')
  }
}

/**
 * 填充所有墙壁
 */
const fillAllWalls = () => {
  if (renderer) {
    renderer.fillWalls()
    ElMessage.success('已填充所有墙壁')
  }
}

/**
 * 处理主题变化
 */
const handleThemeChange = (colors: ThemeColors) => {
  if (renderer) {
    renderer.setColors(themeService.getMazeColors())
  }
}

/**
 * 加载预设迷宫
 */
const handleLoadPreset = (config: MazeConfig) => {
  mazeConfig.value = config
  rows.value = config.rows
  cols.value = config.cols
  
  // 更新渲染器
  if (renderer) {
    renderer.setMaze(config)
  }
  
  // 清除之前的搜索结果
  result.value = undefined
  searchSteps.value = []
  
  ElMessage.success(`已加载预设迷宫 (${config.rows}×${config.cols})`)
}

/**
 * 导入迷宫
 */
const handleImportMaze = (config: MazeConfig) => {
  mazeConfig.value = config
  rows.value = config.rows
  cols.value = config.cols
  
  // 更新渲染器
  if (renderer) {
    renderer.setMaze(config)
  }
  
  // 清除之前的搜索结果
  result.value = undefined
  searchSteps.value = []
}

/**
 * 从历史记录重新加载
 */
const handleHistoryReload = (config: MazeConfig, algo: string, heur: string) => {
  mazeConfig.value = config
  rows.value = config.rows
  cols.value = config.cols
  algorithm.value = algo
  heuristic.value = heur
  
  // 更新渲染器
  if (renderer) {
    renderer.setMaze(config)
  }
  
  // 清除之前的搜索结果
  result.value = undefined
  searchSteps.value = []
}

/**
 * 初始化WebSocket
 */
const initWebSocket = async () => {
  wsService = new WebSocketService()
  
  // 设置回调
  wsService
    .onConnected((clientId) => {
      console.log('[前端] WebSocket已连接, 客户端ID:', clientId)
      ElMessage.success('WebSocket连接成功')
    })
    .onStep((step) => {
      // 实时模式下更新渲染器
      if (solveMode.value === 'realtime' && renderer) {
        renderer.updateSearchState(
          step.current,
          step.open_list,
          step.closed_list
        )
      }
      // 保存步骤用于回放
      searchSteps.value.push(step)
    })
    .onProgress((prog, msg) => {
      progress.value = prog
      progressMessage.value = msg
    })
    .onComplete((res) => {
      result.value = res
      solving.value = false
      progress.value = 100
      
      // 保存到历史记录
      if (mazeConfig.value) {
        historyService.saveRecord(
          mazeConfig.value,
          {
            algorithm: algorithm.value as any,
            heuristic: heuristic.value as any,
            weight: 1.0,
            allow_diagonal: false
          },
          res
        )
        console.log('[MazeView] 历史记录已保存(WebSocket):', res.path_length, '节点')
      }
      
      // 显示最终路径
      if (renderer && res.success && res.path) {
        renderer.showFinalPath(res.path)
      }
      
      if (res.success) {
        ElMessage.success(`求解成功! 路径长度: ${res.path_length}, 扩展节点: ${res.expanded_nodes}`)
        activeTab.value = 'stats'
      } else {
        ElMessage.warning(res.message || '未找到路径')
      }
    })
    .onError((msg) => {
      ElMessage.error(`错误: ${msg}`)
      solving.value = false
    })
    .onDisconnect(() => {
      ElMessage.warning('WebSocket连接断开')
    })
  
  // 连接
  try {
    await wsService.connect()
  } catch (error) {
    ElMessage.error('WebSocket连接失败，将无法使用实时求解功能')
    console.error('WebSocket连接失败:', error)
  }
}

/**
 * 初始化渲染器
 */
const initRenderer = () => {
  if (!canvasRef.value) return
  
  renderer = new MazeRenderer(canvasRef.value, {
    cellSize: 25,
    padding: 10,
    colors: themeService.getMazeColors()
  })
  
  // 设置迷宫更改回调
  renderer.setOnMazeChange(handleMazeChange)
}

// 主题变化处理器（用于清理）
const themeChangeHandler = (colors: ThemeColors) => {
  handleThemeChange(colors)
}

onMounted(async () => {
  // 初始化画布
  if (canvasRef.value) {
    canvasRef.value.width = 1000
    canvasRef.value.height = 700
  }
  
  // 初始化渲染器
  initRenderer()
  
  // 注册主题变化监听
  themeService.onThemeChange(themeChangeHandler)
  
  // 初始化WebSocket
  await initWebSocket()
  
  // 生成初始迷宫
  await generateMaze()
})

onUnmounted(() => {
  // 移除主题监听
  themeService.removeListener(themeChangeHandler)
  // 断开WebSocket
  if (wsService) {
    wsService.disconnect()
  }
  // 销毁渲染器
  if (renderer) {
    renderer.destroy()
  }
})
</script>

<style scoped>
.maze-view {
  display: grid;
  grid-template-columns: 460px 1fr 540px;
  gap: 16px;
  height: 100%;
  padding: 16px;
}

.control-panel,
.statistics-panel {
  overflow-y: auto;
}

.maze-canvas-container {
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: auto;
}

.canvas-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.maze-canvas {
  border: 1px solid var(--border-color, #dcdfe6);
  border-radius:14px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  font-weight: 600;
  font-size: 16px;
}

.text-center {
  text-align: center;
  line-height: 32px;
}

.stats {
  padding: 8px 0;
}

.progress-text {
  margin-top: 8px;
  font-size: 13px;
  color: var(--text-secondary, #909399);
  text-align: center;
}

.theme-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  padding: 0 4px;
}

.panel-title {
  font-weight: 800;
  font-size: 16px;
  color: var(--text-color, #303133);
}
</style>
