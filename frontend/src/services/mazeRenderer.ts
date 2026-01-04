/**
 * 迷宫画布渲染器
 * 负责在Canvas上绘制迷宫、路径、搜索过程等
 * 支持手绘迷宫功能
 */

import type { Position } from './websocket'

export interface MazeConfig {
  rows: number
  cols: number
  grid: number[][]
  start: Position
  end: Position
}

export interface RenderOptions {
  cellSize?: number
  padding?: number
  showGrid?: boolean
  showOpenList?: boolean
  showClosedList?: boolean
  showPath?: boolean
  colors?: {
    wall: string
    path: string
    start: string
    end: string
    current: string
    openList: string
    closedList: string
    finalPath: string
  }
}

// 编辑模式
export type EditMode = 'none' | 'wall' | 'erase' | 'start' | 'end'

// 迷宫更改回调
export interface MazeChangeCallback {
  (maze: MazeConfig): void
}

// 节点信息
export interface NodeInfo {
  g: number
  h: number
  f: number
  parent?: Position
}

export class MazeRenderer {
  private canvas: HTMLCanvasElement
  private ctx: CanvasRenderingContext2D
  private maze: MazeConfig | null = null
  private cellSize = 30
  private padding = 10
  
  // 状态数据
  private currentNode: Position | null = null
  private openList: Position[] = []
  private closedList: Position[] = []
  private finalPath: Position[] = []
  
  // 节点信息存储（用于tooltip显示）
  private nodeInfoMap: Map<string, NodeInfo> = new Map()
  private showTooltip = true
  private tooltipElement: HTMLDivElement | null = null
  
  // 热力图数据
  private visitFrequency: Map<string, number> = new Map()
  private showHeatmap = false
  private heatmapIntensity = 0.7  // 热力图强度 0-1
  
  // 显示选项
  private showOpenList = true
  private showClosedList = true
  private showPath = true
  
  // 手绘迷宫相关
  private editMode: EditMode = 'none'
  private isDrawing = false
  private lastDrawnCell: Position | null = null
  private onMazeChange: MazeChangeCallback | null = null
  private hoverCell: Position | null = null
  
  // 颜色配置
  private colors = {
    wall: '#2c3e50',
    path: '#ffffff',
    start: '#67C23A',
    end: '#F56C6C',
    current: '#409EFF',
    openList: '#E6A23C',
    closedList: '#909399',
    finalPath: '#67C23A',
    grid: '#e0e0e0',
    hover: 'rgba(64, 158, 255, 0.3)'
  }

  constructor(canvas: HTMLCanvasElement, options?: RenderOptions) {
    this.canvas = canvas
    const ctx = canvas.getContext('2d')
    if (!ctx) {
      throw new Error('无法获取Canvas上下文')
    }
    this.ctx = ctx
    
    if (options) {
      this.cellSize = options.cellSize || this.cellSize
      this.padding = options.padding || this.padding
      this.showOpenList = options.showOpenList ?? this.showOpenList
      this.showClosedList = options.showClosedList ?? this.showClosedList
      this.showPath = options.showPath ?? this.showPath
      if (options.colors) {
        this.colors = { ...this.colors, ...options.colors }
      }
    }
    
    // 初始化鼠标事件监听
    this.initMouseEvents()
    
    // 创建tooltip元素
    this.createTooltip()
  }

  /**
   * 创建tooltip元素
   */
  private createTooltip() {
    this.tooltipElement = document.createElement('div')
    this.tooltipElement.className = 'maze-node-tooltip'
    this.tooltipElement.style.cssText = `
      position: fixed;
      background: rgba(0, 0, 0, 0.85);
      color: white;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 12px;
      pointer-events: none;
      z-index: 1000;
      display: none;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
      min-width: 120px;
    `
    document.body.appendChild(this.tooltipElement)
  }

  /**
   * 初始化鼠标事件
   */
  private initMouseEvents() {
    this.canvas.addEventListener('mousedown', this.handleMouseDown.bind(this))
    this.canvas.addEventListener('mousemove', this.handleMouseMove.bind(this))
    this.canvas.addEventListener('mouseup', this.handleMouseUp.bind(this))
    this.canvas.addEventListener('mouseleave', this.handleMouseLeave.bind(this))
  }

  /**
   * 获取鼠标位置对应的单元格坐标
   */
  private getCellFromMouseEvent(e: MouseEvent): Position | null {
    if (!this.maze) return null
    
    const rect = this.canvas.getBoundingClientRect()
    const x = e.clientX - rect.left - this.padding
    const y = e.clientY - rect.top - this.padding
    
    const col = Math.floor(x / this.cellSize)
    const row = Math.floor(y / this.cellSize)
    
    if (col >= 0 && col < this.maze.cols && row >= 0 && row < this.maze.rows) {
      return { x: col, y: row }
    }
    return null
  }

  /**
   * 鼠标按下事件
   */
  private handleMouseDown(e: MouseEvent) {
    if (this.editMode === 'none' || !this.maze) return
    
    const cell = this.getCellFromMouseEvent(e)
    if (!cell) return
    
    this.isDrawing = true
    this.applyEdit(cell)
    this.lastDrawnCell = cell
  }

  /**
   * 鼠标移动事件
   */
  private handleMouseMove(e: MouseEvent) {
    if (!this.maze) return
    
    const cell = this.getCellFromMouseEvent(e)
    
    // 更新悬停高亮
    if (this.editMode !== 'none') {
      this.hoverCell = cell
      this.render()
    }
    
    // 显示节点信息tooltip
    if (this.showTooltip && cell && this.editMode === 'none') {
      this.updateTooltip(e, cell)
    } else {
      this.hideTooltip()
    }
    
    // 拖拽绘制
    if (this.isDrawing && cell && this.lastDrawnCell) {
      if (cell.x !== this.lastDrawnCell.x || cell.y !== this.lastDrawnCell.y) {
        this.applyEdit(cell)
        this.lastDrawnCell = cell
      }
    }
  }

  /**
   * 鼠标松开事件
   */
  private handleMouseUp() {
    this.isDrawing = false
    this.lastDrawnCell = null
  }

  /**
   * 鼠标离开事件
   */
  private handleMouseLeave() {
    this.isDrawing = false
    this.lastDrawnCell = null
    this.hoverCell = null
    this.hideTooltip()
    if (this.editMode !== 'none') {
      this.render()
    }
  }

  /**
   * 更新tooltip显示
   */
  private updateTooltip(e: MouseEvent, cell: Position) {
    if (!this.tooltipElement || !this.maze) return
    
    const key = `${cell.x},${cell.y}`
    const nodeInfo = this.nodeInfoMap.get(key)
    const visitCount = this.visitFrequency.get(key) || 0
    
    // 检查单元格类型
    const isWall = this.maze.grid[cell.y][cell.x] === 1
    const isStart = cell.x === this.maze.start.x && cell.y === this.maze.start.y
    const isEnd = cell.x === this.maze.end.x && cell.y === this.maze.end.y
    const isInPath = this.finalPath.some(p => p.x === cell.x && p.y === cell.y)
    const isInOpen = this.openList.some(p => p.x === cell.x && p.y === cell.y)
    const isInClosed = this.closedList.some(p => p.x === cell.x && p.y === cell.y)
    
    let html = `<div style="margin-bottom: 4px; font-weight: bold; border-bottom: 1px solid #555; padding-bottom: 4px;">
      📍 位置: (${cell.x}, ${cell.y})
    </div>`
    
    // 显示单元格状态
    let status = ''
    if (isWall) status = '🧱 墙壁'
    else if (isStart) status = '🟢 起点'
    else if (isEnd) status = '🔴 终点'
    else if (isInPath) status = '⭐ 最终路径'
    else if (isInOpen) status = '🟡 开放列表'
    else if (isInClosed) status = '⚫ 关闭列表'
    else status = '⬜ 空地'
    
    html += `<div style="margin-bottom: 4px;">状态: ${status}</div>`
    
    // 显示访问频率
    if (visitCount > 0) {
      html += `<div style="margin-bottom: 4px;">🔥 访问次数: <span style="color: #F56C6C; font-weight: bold;">${visitCount}</span></div>`
    }
    
    // 如果有节点信息，显示f/g/h值
    if (nodeInfo) {
      html += `
        <div style="font-family: monospace; line-height: 1.6;">
          <div>g(实际代价): <span style="color: #67C23A;">${nodeInfo.g.toFixed(2)}</span></div>
          <div>h(估计代价): <span style="color: #E6A23C;">${nodeInfo.h.toFixed(2)}</span></div>
          <div>f(总代价): <span style="color: #409EFF; font-weight: bold;">${nodeInfo.f.toFixed(2)}</span></div>
        </div>
      `
      if (nodeInfo.parent) {
        html += `<div style="margin-top: 4px;">← 父节点: (${nodeInfo.parent.x}, ${nodeInfo.parent.y})</div>`
      }
    }
    
    this.tooltipElement.innerHTML = html
    this.tooltipElement.style.display = 'block'
    this.tooltipElement.style.left = `${e.clientX + 15}px`
    this.tooltipElement.style.top = `${e.clientY + 15}px`
    
    // 确保tooltip不超出视口
    const rect = this.tooltipElement.getBoundingClientRect()
    if (rect.right > window.innerWidth) {
      this.tooltipElement.style.left = `${e.clientX - rect.width - 15}px`
    }
    if (rect.bottom > window.innerHeight) {
      this.tooltipElement.style.top = `${e.clientY - rect.height - 15}px`
    }
  }

  /**
   * 隐藏tooltip
   */
  private hideTooltip() {
    if (this.tooltipElement) {
      this.tooltipElement.style.display = 'none'
    }
  }

  /**
   * 应用编辑操作
   */
  private applyEdit(cell: Position) {
    if (!this.maze) return
    
    const { x, y } = cell
    const isStart = x === this.maze.start.x && y === this.maze.start.y
    const isEnd = x === this.maze.end.x && y === this.maze.end.y
    
    switch (this.editMode) {
      case 'wall':
        // 不能在起点/终点绘制墙壁
        if (!isStart && !isEnd) {
          this.maze.grid[y][x] = 1
          this.notifyMazeChange()
        }
        break
        
      case 'erase':
        // 不能擦除起点/终点
        if (!isStart && !isEnd) {
          this.maze.grid[y][x] = 0
          this.notifyMazeChange()
        }
        break
        
      case 'start':
        // 移动起点（不能放在墙壁或终点上）
        if (this.maze.grid[y][x] === 0 && !isEnd) {
          this.maze.start = { x, y }
          this.notifyMazeChange()
        }
        break
        
      case 'end':
        // 移动终点（不能放在墙壁或起点上）
        if (this.maze.grid[y][x] === 0 && !isStart) {
          this.maze.end = { x, y }
          this.notifyMazeChange()
        }
        break
    }
    
    this.render()
  }

  /**
   * 通知迷宫更改
   */
  private notifyMazeChange() {
    if (this.onMazeChange && this.maze) {
      // 创建迷宫配置的深拷贝
      const mazeCopy: MazeConfig = {
        rows: this.maze.rows,
        cols: this.maze.cols,
        grid: this.maze.grid.map(row => [...row]),
        start: { ...this.maze.start },
        end: { ...this.maze.end }
      }
      this.onMazeChange(mazeCopy)
    }
  }

  /**
   * 设置编辑模式
   */
  setEditMode(mode: EditMode) {
    this.editMode = mode
    this.canvas.style.cursor = mode === 'none' ? 'default' : 'crosshair'
    if (mode === 'none') {
      this.hoverCell = null
    }
    this.render()
  }

  /**
   * 获取当前编辑模式
   */
  getEditMode(): EditMode {
    return this.editMode
  }

  /**
   * 设置迷宫更改回调
   */
  setOnMazeChange(callback: MazeChangeCallback | null) {
    this.onMazeChange = callback
  }

  /**
   * 获取当前迷宫配置
   */
  getMaze(): MazeConfig | null {
    if (!this.maze) return null
    return {
      rows: this.maze.rows,
      cols: this.maze.cols,
      grid: this.maze.grid.map(row => [...row]),
      start: { ...this.maze.start },
      end: { ...this.maze.end }
    }
  }

  /**
   * 清空所有墙壁
   */
  clearWalls() {
    if (!this.maze) return
    for (let row = 0; row < this.maze.rows; row++) {
      for (let col = 0; col < this.maze.cols; col++) {
        this.maze.grid[row][col] = 0
      }
    }
    this.notifyMazeChange()
    this.render()
  }

  /**
   * 填充所有墙壁
   */
  fillWalls() {
    if (!this.maze) return
    for (let row = 0; row < this.maze.rows; row++) {
      for (let col = 0; col < this.maze.cols; col++) {
        // 保留起点和终点
        const isStart = col === this.maze.start.x && row === this.maze.start.y
        const isEnd = col === this.maze.end.x && row === this.maze.end.y
        if (!isStart && !isEnd) {
          this.maze.grid[row][col] = 1
        }
      }
    }
    this.notifyMazeChange()
    this.render()
  }

  /**
   * 销毁渲染器，移除事件监听
   */
  destroy() {
    this.canvas.removeEventListener('mousedown', this.handleMouseDown.bind(this))
    this.canvas.removeEventListener('mousemove', this.handleMouseMove.bind(this))
    this.canvas.removeEventListener('mouseup', this.handleMouseUp.bind(this))
    this.canvas.removeEventListener('mouseleave', this.handleMouseLeave.bind(this))
    
    // 移除tooltip元素
    if (this.tooltipElement && this.tooltipElement.parentNode) {
      this.tooltipElement.parentNode.removeChild(this.tooltipElement)
      this.tooltipElement = null
    }
  }

  /**
   * 设置迷宫数据
   */
  setMaze(maze: MazeConfig) {
    this.maze = maze
    this.resize()
    this.clear()
    this.drawMaze()
  }

  /**
   * 调整画布大小
   */
  private resize() {
    if (!this.maze) return
    
    const width = this.maze.cols * this.cellSize + this.padding * 2
    const height = this.maze.rows * this.cellSize + this.padding * 2
    
    this.canvas.width = width
    this.canvas.height = height
  }

  /**
   * 清空画布
   */
  clear() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height)
    this.currentNode = null
    this.openList = []
    this.closedList = []
    this.finalPath = []
    this.nodeInfoMap.clear()
    this.visitFrequency.clear()  // 清空访问频率数据
  }

  /**
   * 绘制迷宫
   */
  drawMaze() {
    if (!this.maze) return
    
    // 绘制网格背景
    this.ctx.fillStyle = this.colors.path
    this.ctx.fillRect(this.padding, this.padding, 
      this.maze.cols * this.cellSize, 
      this.maze.rows * this.cellSize)
    
    // 绘制墙壁
    for (let row = 0; row < this.maze.rows; row++) {
      for (let col = 0; col < this.maze.cols; col++) {
        if (this.maze.grid[row][col] === 1) {
          this.drawCell(col, row, this.colors.wall)
        }
      }
    }
    
    // 绘制网格线
    this.drawGrid()
    
    // 绘制起点和终点
    this.drawSpecialCell(this.maze.start.x, this.maze.start.y, this.colors.start, 'S')
    this.drawSpecialCell(this.maze.end.x, this.maze.end.y, this.colors.end, 'E')
  }

  /**
   * 绘制网格线
   */
  private drawGrid() {
    if (!this.maze) return
    
    this.ctx.strokeStyle = this.colors.grid
    this.ctx.lineWidth = 0.5
    
    // 竖线
    for (let col = 0; col <= this.maze.cols; col++) {
      const x = this.padding + col * this.cellSize
      this.ctx.beginPath()
      this.ctx.moveTo(x, this.padding)
      this.ctx.lineTo(x, this.padding + this.maze.rows * this.cellSize)
      this.ctx.stroke()
    }
    
    // 横线
    for (let row = 0; row <= this.maze.rows; row++) {
      const y = this.padding + row * this.cellSize
      this.ctx.beginPath()
      this.ctx.moveTo(this.padding, y)
      this.ctx.lineTo(this.padding + this.maze.cols * this.cellSize, y)
      this.ctx.stroke()
    }
  }

  /**
   * 绘制单元格
   */
  private drawCell(col: number, row: number, color: string, alpha: number = 1.0) {
    const x = this.padding + col * this.cellSize
    const y = this.padding + row * this.cellSize
    
    this.ctx.globalAlpha = alpha
    this.ctx.fillStyle = color
    this.ctx.fillRect(x + 1, y + 1, this.cellSize - 2, this.cellSize - 2)
    this.ctx.globalAlpha = 1.0
  }

  /**
   * 绘制特殊单元格（起点/终点）
   */
  private drawSpecialCell(col: number, row: number, color: string, text: string) {
    this.drawCell(col, row, color)
    
    const x = this.padding + col * this.cellSize + this.cellSize / 2
    const y = this.padding + row * this.cellSize + this.cellSize / 2
    
    this.ctx.fillStyle = '#ffffff'
    this.ctx.font = `bold ${this.cellSize / 2}px Arial`
    this.ctx.textAlign = 'center'
    this.ctx.textBaseline = 'middle'
    this.ctx.fillText(text, x, y)
  }

  /**
   * 更新搜索状态
   */
  updateSearchState(current: Position, openList: Position[], closedList: Position[]) {
    this.currentNode = current
    this.openList = openList
    this.closedList = closedList
    
    // 更新访问频率（用于热力图）
    this.updateVisitFrequency(current)
    this.updateVisitFrequency(openList)
    this.updateVisitFrequency(closedList)
    
    this.render()
  }
  
  /**
   * 更新节点访问频率
   */
  private updateVisitFrequency(positions: Position | Position[]) {
    if (!positions) return
    
    const posArray = Array.isArray(positions) ? positions : [positions]
    for (const pos of posArray) {
      if (!pos) continue  // 跳过undefined/null
      const key = `${pos.x},${pos.y}`
      const current = this.visitFrequency.get(key) || 0
      this.visitFrequency.set(key, current + 1)
    }
  }
  
  /**
   * 获取热力图颜色
   */
  private getHeatmapColor(visitCount: number, maxVisits: number): string {
    if (visitCount === 0) return 'rgba(0, 0, 0, 0)'
    
    // 归一化访问次数 0-1
    const normalized = Math.min(visitCount / maxVisits, 1)
    const intensity = normalized * this.heatmapIntensity
    
    // 使用颜色渐变：蓝色(低) -> 绿色 -> 黄色 -> 红色(高)
    let r, g, b
    if (intensity < 0.25) {
      // 蓝色到青色
      r = 0
      g = Math.floor(intensity * 4 * 255)
      b = 255
    } else if (intensity < 0.5) {
      // 青色到绿色
      r = 0
      g = 255
      b = Math.floor((0.5 - intensity) * 4 * 255)
    } else if (intensity < 0.75) {
      // 绿色到黄色
      r = Math.floor((intensity - 0.5) * 4 * 255)
      g = 255
      b = 0
    } else {
      // 黄色到红色
      r = 255
      g = Math.floor((1 - intensity) * 4 * 255)
      b = 0
    }
    
    return `rgba(${r}, ${g}, ${b}, 0.6)`
  }
  
  /**
   * 绘制热力图
   */
  private drawHeatmap() {
    if (!this.maze || !this.showHeatmap) return
    
    // 找出最大访问次数
    let maxVisits = 0
    for (const count of this.visitFrequency.values()) {
      maxVisits = Math.max(maxVisits, count)
    }
    
    if (maxVisits === 0) return
    
    // 绘制每个被访问过的节点
    for (const [key, count] of this.visitFrequency.entries()) {
      const [x, y] = key.split(',').map(Number)
      if (!this.isSpecialCell({ x, y })) {
        const color = this.getHeatmapColor(count, maxVisits)
        this.drawCell(x, y, color)
      }
    }
  }

  /**
   * 更新节点信息（用于tooltip显示f/g/h值）
   */
  updateNodeInfo(position: Position, info: NodeInfo) {
    const key = `${position.x},${position.y}`
    this.nodeInfoMap.set(key, info)
  }

  /**
   * 批量更新节点信息
   */
  updateNodeInfoBatch(nodes: Array<{ position: Position; info: NodeInfo }>) {
    for (const node of nodes) {
      const key = `${node.position.x},${node.position.y}`
      this.nodeInfoMap.set(key, node.info)
    }
  }

  /**
   * 清除节点信息
   */
  clearNodeInfo() {
    this.nodeInfoMap.clear()
  }

  /**
   * 设置是否显示tooltip
   */
  setShowTooltip(show: boolean) {
    this.showTooltip = show
    if (!show) {
      this.hideTooltip()
    }
  }

  /**
   * 显示最终路径
   */
  showFinalPath(path: Position[]) {
    this.finalPath = path
    this.render()
  }

  /**
   * 渲染完整场景
   */
  render() {
    if (!this.maze) return
    
    // 清空并重绘迷宫基础
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height)
    this.drawMaze()
    
    // 绘制热力图（如果启用）
    if (this.showHeatmap) {
      this.drawHeatmap()
    } else {
      // 绘制closed列表（已访问节点）
      if (this.showClosedList) {
        for (const pos of this.closedList) {
          if (!this.isSpecialCell(pos)) {
            this.drawCell(pos.x, pos.y, this.colors.closedList, 0.5)
          }
        }
      }
      
      // 绘制open列表（待访问节点）
      if (this.showOpenList) {
        for (const pos of this.openList) {
          if (!this.isSpecialCell(pos)) {
            this.drawCell(pos.x, pos.y, this.colors.openList, 0.6)
          }
        }
      }
      
      // 绘制当前节点
      if (this.currentNode && !this.isSpecialCell(this.currentNode)) {
        this.drawCell(this.currentNode.x, this.currentNode.y, this.colors.current, 0.8)
      }
    }
    
    // 绘制最终路径
    if (this.showPath && this.finalPath.length > 0) {
      this.drawPath(this.finalPath)
    }
    
    // 绘制悬停高亮（编辑模式下）
    if (this.hoverCell && this.editMode !== 'none') {
      this.drawHoverHighlight(this.hoverCell)
    }
    
    // 重绘起点和终点（确保在最上层）
    this.drawSpecialCell(this.maze.start.x, this.maze.start.y, this.colors.start, 'S')
    this.drawSpecialCell(this.maze.end.x, this.maze.end.y, this.colors.end, 'E')
  }

  /**
   * 绘制悬停高亮
   */
  private drawHoverHighlight(cell: Position) {
    const x = this.padding + cell.x * this.cellSize
    const y = this.padding + cell.y * this.cellSize
    
    this.ctx.fillStyle = this.colors.hover
    this.ctx.fillRect(x + 1, y + 1, this.cellSize - 2, this.cellSize - 2)
    
    // 绘制边框
    this.ctx.strokeStyle = '#409EFF'
    this.ctx.lineWidth = 2
    this.ctx.strokeRect(x + 1, y + 1, this.cellSize - 2, this.cellSize - 2)
  }

  /**
   * 绘制路径线
   */
  private drawPath(path: Position[]) {
    if (path.length < 2) return
    
    this.ctx.strokeStyle = this.colors.finalPath
    this.ctx.lineWidth = 3
    this.ctx.lineCap = 'round'
    this.ctx.lineJoin = 'round'
    
    this.ctx.beginPath()
    
    const firstPos = path[0]
    const firstX = this.padding + firstPos.x * this.cellSize + this.cellSize / 2
    const firstY = this.padding + firstPos.y * this.cellSize + this.cellSize / 2
    this.ctx.moveTo(firstX, firstY)
    
    for (let i = 1; i < path.length; i++) {
      const pos = path[i]
      const x = this.padding + pos.x * this.cellSize + this.cellSize / 2
      const y = this.padding + pos.y * this.cellSize + this.cellSize / 2
      this.ctx.lineTo(x, y)
    }
    
    this.ctx.stroke()
  }

  /**
   * 判断是否为特殊单元格（起点/终点）
   */
  private isSpecialCell(pos: Position): boolean {
    if (!this.maze) return false
    return (pos.x === this.maze.start.x && pos.y === this.maze.start.y) ||
           (pos.x === this.maze.end.x && pos.y === this.maze.end.y)
  }

  /**
   * 重置渲染器
   */
  reset() {
    this.clear()
    if (this.maze) {
      this.drawMaze()
    }
  }

  /**
   * 设置显示选项
   */
  setDisplayOptions(options: { showOpenList?: boolean, showClosedList?: boolean, showPath?: boolean }) {
    if (options.showOpenList !== undefined) this.showOpenList = options.showOpenList
    if (options.showClosedList !== undefined) this.showClosedList = options.showClosedList
    if (options.showPath !== undefined) this.showPath = options.showPath
    this.render()
  }
  
  /**
   * 设置热力图显示
   */
  setShowHeatmap(show: boolean) {
    this.showHeatmap = show
    this.render()
  }
  
  /**
   * 获取热力图状态
   */
  getShowHeatmap(): boolean {
    return this.showHeatmap
  }
  
  /**
   * 设置热力图强度
   */
  setHeatmapIntensity(intensity: number) {
    this.heatmapIntensity = Math.max(0, Math.min(1, intensity))
    if (this.showHeatmap) {
      this.render()
    }
  }
  
  /**
   * 获取热力图强度
   */
  getHeatmapIntensity(): number {
    return this.heatmapIntensity
  }
  
  /**
   * 清除热力图数据
   */
  clearHeatmap() {
    this.visitFrequency.clear()
    this.render()
  }

  /**
   * 获取单元格大小
   */
  getCellSize(): number {
    return this.cellSize
  }

  /**
   * 设置单元格大小
   */
  setCellSize(size: number) {
    this.cellSize = size
    if (this.maze) {
      this.resize()
      this.render()
    }
  }

  /**
   * 设置颜色配置
   */
  setColors(colors: Partial<typeof this.colors>) {
    this.colors = { ...this.colors, ...colors }
    this.render()
  }

  /**
   * 获取当前颜色配置
   */
  getColors() {
    return { ...this.colors }
  }
}
