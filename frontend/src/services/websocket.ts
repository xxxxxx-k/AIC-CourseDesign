/**
 * WebSocket服务
 * 管理与后端的WebSocket连接，实时接收求解步骤和进度
 */

export interface Position {
  x: number
  y: number
}

export interface SearchStep {
  current: Position
  neighbors: Position[]
  open_list: Position[]
  closed_list: Position[]
}

export interface SearchResult {
  success: boolean
  path: Position[]
  path_length: number
  expanded_nodes: number
  generated_nodes: number
  execution_time: number
  message: string
}

export type MessageType = 'connected' | 'step' | 'progress' | 'complete' | 'error' | 'ping'

export interface WebSocketMessage {
  type: MessageType
  data?: any
  progress?: number
  message?: string
  client_id?: string
  timestamp?: string
}

export class WebSocketService {
  private ws: WebSocket | null = null
  private url: string
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectInterval = 3000
  
  // 回调函数
  private onConnectedCallback?: (clientId: string) => void
  private onStepCallback?: (step: SearchStep) => void
  private onProgressCallback?: (progress: number, message: string) => void
  private onCompleteCallback?: (result: SearchResult) => void
  private onErrorCallback?: (message: string) => void
  private onDisconnectCallback?: () => void

  constructor(url: string = 'ws://localhost:8000/api/ws/solve') {
    this.url = url
  }

  /**
   * 连接WebSocket
   */
  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(this.url)

        this.ws.onopen = () => {
          console.log('[WebSocket] 连接成功')
          this.reconnectAttempts = 0
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data)
            this.handleMessage(message)
          } catch (error) {
            console.error('[WebSocket] 解析消息失败:', error)
          }
        }

        this.ws.onerror = (error) => {
          console.error('[WebSocket] 连接错误:', error)
          reject(error)
        }

        this.ws.onclose = () => {
          console.log('[WebSocket] 连接关闭')
          this.onDisconnectCallback?.()
          this.attemptReconnect()
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  /**
   * 处理收到的消息
   */
  private handleMessage(message: WebSocketMessage) {
    switch (message.type) {
      case 'connected':
        console.log('[WebSocket] 客户端ID:', message.client_id)
        this.onConnectedCallback?.(message.client_id || '')
        break

      case 'step':
        this.onStepCallback?.(message.data)
        break

      case 'progress':
        this.onProgressCallback?.(message.progress || 0, message.message || '')
        break

      case 'complete':
        console.log('[WebSocket] 求解完成')
        this.onCompleteCallback?.(message.data)
        break

      case 'error':
        console.error('[WebSocket] 错误:', message.message)
        this.onErrorCallback?.(message.message || '未知错误')
        break

      case 'ping':
        // 响应心跳
        this.send({ action: 'pong' })
        break

      default:
        console.warn('[WebSocket] 未知消息类型:', message.type)
    }
  }

  /**
   * 发送消息
   */
  send(data: any) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.error('[WebSocket] 连接未打开，无法发送消息')
    }
  }

  /**
   * 开始求解
   */
  startSolve(mazeConfig: any, algorithmConfig: any) {
    this.send({
      action: 'start',
      data: {
        maze: mazeConfig,
        algorithm: algorithmConfig,
        return_steps: true
      }
    })
  }

  /**
   * 停止求解
   */
  stopSolve() {
    this.send({ action: 'stop' })
  }

  /**
   * 尝试重连
   */
  private attemptReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('[WebSocket] 超过最大重连次数')
      return
    }

    this.reconnectAttempts++
    console.log(`[WebSocket] 尝试重连 (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)

    setTimeout(() => {
      this.connect().catch((error) => {
        console.error('[WebSocket] 重连失败:', error)
      })
    }, this.reconnectInterval)
  }

  /**
   * 断开连接
   */
  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  /**
   * 设置回调函数
   */
  onConnected(callback: (clientId: string) => void) {
    this.onConnectedCallback = callback
    return this
  }

  onStep(callback: (step: SearchStep) => void) {
    this.onStepCallback = callback
    return this
  }

  onProgress(callback: (progress: number, message: string) => void) {
    this.onProgressCallback = callback
    return this
  }

  onComplete(callback: (result: SearchResult) => void) {
    this.onCompleteCallback = callback
    return this
  }

  onError(callback: (message: string) => void) {
    this.onErrorCallback = callback
    return this
  }

  onDisconnect(callback: () => void) {
    this.onDisconnectCallback = callback
    return this
  }

  /**
   * 获取连接状态
   */
  get isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN
  }
}
