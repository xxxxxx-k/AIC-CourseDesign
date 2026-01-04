/**
 * 主题服务
 * 管理明暗模式和自定义颜色配置
 */

export type ThemeMode = 'light' | 'dark' | 'auto'

export interface ThemeColors {
  // 迷宫颜色
  wall: string
  path: string
  start: string
  end: string
  current: string
  openList: string
  closedList: string
  finalPath: string
  grid: string
  
  // UI颜色
  background: string
  cardBackground: string
  text: string
  textSecondary: string
  border: string
  primary: string
}

// 预设主题
export const lightTheme: ThemeColors = {
  wall: '#2c3e50',
  path: '#ffffff',
  start: '#67C23A',
  end: '#F56C6C',
  current: '#409EFF',
  openList: '#E6A23C',
  closedList: '#909399',
  finalPath: '#67C23A',
  grid: '#e0e0e0',
  background: '#f5f5f5',
  cardBackground: '#ffffff',
  text: '#303133',
  textSecondary: '#606266',
  border: '#dcdfe6',
  primary: '#409EFF'
}

export const darkTheme: ThemeColors = {
  wall: '#1a1a2e',
  path: '#2d2d44',
  start: '#67C23A',
  end: '#F56C6C',
  current: '#409EFF',
  openList: '#E6A23C',
  closedList: '#606266',
  finalPath: '#95d475',
  grid: '#3d3d5c',
  background: '#1a1a2e',
  cardBackground: '#252542',
  text: '#e0e0e0',
  textSecondary: '#a0a0a0',
  border: '#3d3d5c',
  primary: '#409EFF'
}

// 更多预设主题
export const oceanTheme: ThemeColors = {
  wall: '#1e3a5f',
  path: '#e8f4f8',
  start: '#00b894',
  end: '#e17055',
  current: '#0984e3',
  openList: '#fdcb6e',
  closedList: '#636e72',
  finalPath: '#00cec9',
  grid: '#b2bec3',
  background: '#dfe6e9',
  cardBackground: '#ffffff',
  text: '#2d3436',
  textSecondary: '#636e72',
  border: '#b2bec3',
  primary: '#0984e3'
}

export const forestTheme: ThemeColors = {
  wall: '#2d5a27',
  path: '#f0f4e8',
  start: '#27ae60',
  end: '#e74c3c',
  current: '#3498db',
  openList: '#f39c12',
  closedList: '#7f8c8d',
  finalPath: '#2ecc71',
  grid: '#c8d6c5',
  background: '#e8f0e4',
  cardBackground: '#ffffff',
  text: '#2c3e50',
  textSecondary: '#7f8c8d',
  border: '#c8d6c5',
  primary: '#27ae60'
}

const THEME_STORAGE_KEY = 'maze-theme-mode'
const COLORS_STORAGE_KEY = 'maze-theme-colors'

class ThemeService {
  private mode: ThemeMode = 'light'
  private customColors: Partial<ThemeColors> = {}
  private listeners: Array<(colors: ThemeColors) => void> = []

  constructor() {
    this.loadFromStorage()
    this.applyTheme()
    
    // 监听系统主题变化
    if (window.matchMedia) {
      window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
        if (this.mode === 'auto') {
          this.applyTheme()
        }
      })
    }
  }

  /**
   * 从localStorage加载主题设置
   */
  private loadFromStorage() {
    const savedMode = localStorage.getItem(THEME_STORAGE_KEY)
    if (savedMode && ['light', 'dark', 'auto'].includes(savedMode)) {
      this.mode = savedMode as ThemeMode
    }
    
    const savedColors = localStorage.getItem(COLORS_STORAGE_KEY)
    if (savedColors) {
      try {
        this.customColors = JSON.parse(savedColors)
      } catch (e) {
        console.error('Failed to parse saved colors:', e)
      }
    }
  }

  /**
   * 保存主题设置到localStorage
   */
  private saveToStorage() {
    localStorage.setItem(THEME_STORAGE_KEY, this.mode)
    if (Object.keys(this.customColors).length > 0) {
      localStorage.setItem(COLORS_STORAGE_KEY, JSON.stringify(this.customColors))
    }
  }

  /**
   * 获取当前生效的主题颜色
   */
  getColors(): ThemeColors {
    let baseTheme: ThemeColors
    
    if (this.mode === 'auto') {
      const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
      baseTheme = prefersDark ? darkTheme : lightTheme
    } else {
      baseTheme = this.mode === 'dark' ? darkTheme : lightTheme
    }
    
    return { ...baseTheme, ...this.customColors }
  }

  /**
   * 获取当前主题模式
   */
  getMode(): ThemeMode {
    return this.mode
  }

  /**
   * 设置主题模式
   */
  setMode(mode: ThemeMode) {
    this.mode = mode
    this.saveToStorage()
    this.applyTheme()
  }

  /**
   * 设置预设主题
   */
  setPresetTheme(preset: 'light' | 'dark' | 'ocean' | 'forest') {
    switch (preset) {
      case 'light':
        this.customColors = {}
        this.mode = 'light'
        break
      case 'dark':
        this.customColors = {}
        this.mode = 'dark'
        break
      case 'ocean':
        this.customColors = { ...oceanTheme }
        this.mode = 'light'
        break
      case 'forest':
        this.customColors = { ...forestTheme }
        this.mode = 'light'
        break
    }
    this.saveToStorage()
    this.applyTheme()
  }

  /**
   * 设置自定义颜色
   */
  setCustomColor(key: keyof ThemeColors, value: string) {
    this.customColors[key] = value
    this.saveToStorage()
    this.applyTheme()
  }

  /**
   * 重置为默认主题
   */
  resetToDefault() {
    this.customColors = {}
    this.mode = 'light'
    localStorage.removeItem(COLORS_STORAGE_KEY)
    this.saveToStorage()
    this.applyTheme()
  }

  /**
   * 应用主题到DOM
   */
  private applyTheme() {
    const colors = this.getColors()
    const root = document.documentElement
    
    // 设置CSS变量
    root.style.setProperty('--maze-wall', colors.wall)
    root.style.setProperty('--maze-path', colors.path)
    root.style.setProperty('--maze-start', colors.start)
    root.style.setProperty('--maze-end', colors.end)
    root.style.setProperty('--maze-current', colors.current)
    root.style.setProperty('--maze-open', colors.openList)
    root.style.setProperty('--maze-closed', colors.closedList)
    root.style.setProperty('--maze-final-path', colors.finalPath)
    root.style.setProperty('--maze-grid', colors.grid)
    root.style.setProperty('--bg-color', colors.background)
    root.style.setProperty('--card-bg', colors.cardBackground)
    root.style.setProperty('--text-color', colors.text)
    root.style.setProperty('--text-secondary', colors.textSecondary)
    root.style.setProperty('--border-color', colors.border)
    root.style.setProperty('--primary-color', colors.primary)
    
    // 设置body类名
    document.body.classList.remove('theme-light', 'theme-dark')
    if (this.mode === 'auto') {
      const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
      document.body.classList.add(prefersDark ? 'theme-dark' : 'theme-light')
    } else {
      document.body.classList.add(`theme-${this.mode}`)
    }
    
    // 通知监听器
    this.notifyListeners(colors)
  }

  /**
   * 添加主题变化监听器
   */
  onThemeChange(callback: (colors: ThemeColors) => void) {
    this.listeners.push(callback)
    // 立即调用一次
    callback(this.getColors())
  }

  /**
   * 移除监听器
   */
  removeListener(callback: (colors: ThemeColors) => void) {
    this.listeners = this.listeners.filter(l => l !== callback)
  }

  /**
   * 通知所有监听器
   */
  private notifyListeners(colors: ThemeColors) {
    for (const listener of this.listeners) {
      listener(colors)
    }
  }

  /**
   * 获取迷宫渲染器需要的颜色配置
   */
  getMazeColors() {
    const colors = this.getColors()
    return {
      wall: colors.wall,
      path: colors.path,
      start: colors.start,
      end: colors.end,
      current: colors.current,
      openList: colors.openList,
      closedList: colors.closedList,
      finalPath: colors.finalPath,
      grid: colors.grid
    }
  }
}

// 导出单例
export const themeService = new ThemeService()
export default themeService
