/**
 * 类型定义文件
 * 对应后端API的数据模型
 */

// 位置坐标
export interface Position {
  x: number
  y: number
}

// 迷宫配置
export interface MazeConfig {
  rows: number
  cols: number
  grid: number[][]
  start: Position
  end: Position
}

// 算法类型
export type AlgorithmType = 'astar' | 'bidirectional-astar' | 'weighted-astar' | 'theta-star' | 'jps'

// 启发式函数类型
export type HeuristicType = 'manhattan' | 'euclidean' | 'chebyshev' | 'diagonal'

// 算法配置
export interface AlgorithmConfig {
  algorithm: AlgorithmType
  heuristic: HeuristicType
  weight?: number
  allow_diagonal?: boolean
}

// 节点状态
export type NodeState = 'unvisited' | 'open' | 'closed' | 'path' | 'start' | 'end' | 'wall'

// 节点模型
export interface NodeModel {
  position: Position
  g: number
  h: number
  f: number
  parent?: Position
  state?: NodeState
}

// 搜索步骤
export interface SearchStep {
  step_number: number
  current_node: Position
  open_list: Position[]
  closed_list: Position[]
  path: Position[]
  description?: string  // 步骤描述，用于算法学习
  is_key_step?: boolean  // 是否为关键步骤
}

// 搜索结果
export interface SearchResult {
  success: boolean
  path: Position[]
  path_length: number
  expanded_nodes: number
  generated_nodes: number
  execution_time: number
  steps?: SearchStep[]
  message: string
}

// 求解请求
export interface SolveRequest {
  maze: MazeConfig
  algorithm: AlgorithmConfig
  return_steps: boolean
}

// 对比结果
export interface ComparisonResult {
  algorithm: string
  heuristic: string
  result: SearchResult
}

// 迷宫生成请求
export interface MazeGenerateRequest {
  rows: number
  cols: number
  obstacle_density: number
  algorithm?: 'random' | 'dfs' | 'prim'
  seed?: number
}
