/**
 * API接口封装
 */

import axios from 'axios'
import type {
  MazeConfig,
  MazeGenerateRequest,
  SolveRequest,
  SearchResult,
  ComparisonResult,
  AlgorithmConfig
} from '@/types'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// 迷宫相关API
export const mazeApi = {
  // 生成迷宫
  generate(request: MazeGenerateRequest): Promise<MazeConfig> {
    return api.post('/maze/generate', request)
  },

  // 验证迷宫
  validate(maze: MazeConfig): Promise<{ valid: boolean; errors: string[]; has_solution?: boolean }> {
    return api.post('/maze/validate', maze)
  }
}

// 求解相关API
export const solverApi = {
  // 求解路径
  solve(request: SolveRequest): Promise<SearchResult> {
    return api.post('/solve', request)
  },

  // 对比算法
  compare(request: { maze: MazeConfig; algorithms: AlgorithmConfig[] }): Promise<ComparisonResult[]> {
    return api.post('/solve/compare', request)
  }
}

// WebSocket连接
export class SolverWebSocket {
  private ws: WebSocket | null = null
  private onStepCallback?: (step: any) => void
  private onCompleteCallback?: (result: SearchResult) => void
  private onErrorCallback?: (error: any) => void

  connect() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    this.ws = new WebSocket(`${protocol}//${host}/ws/solve`)

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.type === 'step' && this.onStepCallback) {
        this.onStepCallback(data.data)
      } else if (data.type === 'complete' && this.onCompleteCallback) {
        this.onCompleteCallback(data.data)
      } else if (data.type === 'error' && this.onErrorCallback) {
        this.onErrorCallback(data.message)
      }
    }

    this.ws.onerror = (error) => {
      if (this.onErrorCallback) {
        this.onErrorCallback(error)
      }
    }
  }

  solve(request: SolveRequest) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'start',
        data: request
      }))
    }
  }

  onStep(callback: (step: any) => void) {
    this.onStepCallback = callback
  }

  onComplete(callback: (result: SearchResult) => void) {
    this.onCompleteCallback = callback
  }

  onError(callback: (error: any) => void) {
    this.onErrorCallback = callback
  }

  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }
}

export default api
