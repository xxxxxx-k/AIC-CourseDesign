<template>
  <div class="app-header">
    <div class="header-left">
      <h1 class="title">
        <el-icon><Position /></el-icon>
        A*算法迷宫求解系统
      </h1>
    </div>
    <div class="header-right">
      <el-button link @click="showDocs">
        <el-icon><Document /></el-icon>
        文档
      </el-button>
      <el-button link @click="showSettings">
        <el-icon><Setting /></el-icon>
        设置
      </el-button>
    </div>

    <!-- 文档对话框 -->
    <el-dialog v-model="docsVisible" title="📖 使用文档" width="600px">
      <el-scrollbar height="500px">
        <div class="docs-content">
          <el-collapse v-model="activeNames">
            <el-collapse-item title="🎯 功能介绍" name="1">
              <ul>
                <li><strong>迷宫生成：</strong>支持Random、DFS、Prim三种算法生成迷宫</li>
                <li><strong>手绘编辑：</strong>可以手动绘制墙壁、设置起点终点</li>
                <li><strong>算法求解：</strong>支持A*、双向A*、加权A*等多种寻路算法</li>
                <li><strong>可视化：</strong>实时动画展示搜索过程，支持步进回放</li>
                <li><strong>算法对比：</strong>对比多种算法在同一迷宫上的性能</li>
                <li><strong>历史记录：</strong>自动保存求解历史，支持重新加载</li>
              </ul>
            </el-collapse-item>

            <el-collapse-item title="⌨️ 快捷操作" name="2">
              <ul>
                <li>生成迷宫后可立即点击"开始求解"</li>
                <li>手绘模式下点击或拖拽绘制墙壁</li>
                <li>可导入导出迷宫配置</li>
                <li>支持使用预设迷宫模板</li>
              </ul>
            </el-collapse-item>

            <el-collapse-item title="🎨 主题设置" name="3">
              <p>支持浅色/深色/自动三种主题模式，还有4种预设配色方案和自定义颜色。</p>
            </el-collapse-item>

            <el-collapse-item title="📊 算法说明" name="4">
              <ul>
                <li><strong>A*算法：</strong>经典启发式搜索，保证最优路径</li>
                <li><strong>双向A*：</strong>从起点和终点同时搜索，效率更高</li>
                <li><strong>加权A*：</strong>加快搜索速度，可能牺牲最优性</li>
              </ul>
            </el-collapse-item>

            <el-collapse-item title="❓ 常见问题" name="5">
              <ul>
                <li><strong>Q: 为什么找不到路径？</strong><br>A: 检查起点和终点是否被墙壁包围</li>
                <li><strong>Q: 动画太快怎么办？</strong><br>A: 使用"动画回放"模式，可以控制播放速度</li>
                <li><strong>Q: 如何保存迷宫？</strong><br>A: 使用"导出迷宫"功能保存为JSON文件</li>
              </ul>
            </el-collapse-item>
          </el-collapse>
        </div>
      </el-scrollbar>
    </el-dialog>

    <!-- 设置对话框 -->
    <el-dialog v-model="settingsVisible" title="⚙️ 系统设置" width="500px">
      <el-form label-width="120px">
        <el-form-item label="默认迷宫大小">
          <el-slider v-model="settings.defaultMazeSize" :min="10" :max="50" show-stops />
        </el-form-item>
        <el-form-item label="默认障碍密度">
          <el-slider v-model="settings.defaultDensity" :min="0" :max="80" :format-tooltip="(val: number) => `${val}%`" />
        </el-form-item>
        <el-form-item label="自动保存历史">
          <el-switch v-model="settings.autoSaveHistory" />
        </el-form-item>
        <el-form-item label="历史记录上限">
          <el-input-number v-model="settings.maxHistoryRecords" :min="10" :max="100" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="settingsVisible = false">取消</el-button>
        <el-button type="primary" @click="saveSettings">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Position, Document, Setting } from '@element-plus/icons-vue'

const docsVisible = ref(false)
const settingsVisible = ref(false)
const activeNames = ref(['1'])

const settings = ref({
  defaultMazeSize: 20,
  defaultDensity: 30,
  autoSaveHistory: true,
  maxHistoryRecords: 50
})

const showDocs = () => {
  docsVisible.value = true
}

const showSettings = () => {
  settingsVisible.value = true
  loadSettings()
}

const loadSettings = () => {
  try {
    const saved = localStorage.getItem('maze-settings')
    if (saved) {
      settings.value = JSON.parse(saved)
    }
  } catch (error) {
    console.error('加载设置失败:', error)
  }
}

const saveSettings = () => {
  try {
    localStorage.setItem('maze-settings', JSON.stringify(settings.value))
    ElMessage.success('设置已保存')
    settingsVisible.value = false
  } catch (error) {
    ElMessage.error('保存设置失败')
    console.error('保存设置失败:', error)
  }
}
</script>

<style scoped>
.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
  padding: 0 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
}

.title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 600;
  margin: 0;
}

.header-right {
  display: flex;
  gap: 16px;
}

.header-right .el-button {
  color: white;
}

.docs-content {
  padding: 8px 16px;
}

.docs-content ul {
  padding-left: 20px;
  line-height: 1.8;
}

.docs-content li {
  margin: 8px 0;
}

.docs-content strong {
  color: #409EFF;
}
</style>
