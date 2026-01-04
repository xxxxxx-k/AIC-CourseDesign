/**
 * 历史记录服务
 */

import type { SearchResult, MazeConfig, AlgorithmConfig } from '@/types'

export interface HistoryRecord {
  id: string
  timestamp: number
  mazeSize: string
  algorithm: string
  heuristic: string
  result: SearchResult
  mazeConfig?: MazeConfig
}

class HistoryService {
  private readonly STORAGE_KEY = 'maze-solver-history'
  private readonly MAX_RECORDS = 50

  /**
   * 保存历史记录
   */
  saveRecord(
    mazeConfig: MazeConfig,
    algorithmConfig: AlgorithmConfig,
    result: SearchResult
  ): void {
    const record: HistoryRecord = {
      id: `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: Date.now(),
      mazeSize: `${mazeConfig.rows}×${mazeConfig.cols}`,
      algorithm: algorithmConfig.algorithm,
      heuristic: algorithmConfig.heuristic,
      result: result,
      mazeConfig: mazeConfig
    }

    console.log('[HistoryService] 准备保存记录:', record.id, record.mazeSize, record.algorithm)

    const records = this.getAllRecords()
    records.unshift(record)

    // 保留最近的记录
    const trimmedRecords = records.slice(0, this.MAX_RECORDS)

    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(trimmedRecords))
      console.log('[HistoryService] 保存成功，总记录数:', trimmedRecords.length)
    } catch (error) {
      console.error('[HistoryService] 保存历史记录失败:', error)
    }
  }

  /**
   * 获取所有历史记录
   */
  getAllRecords(): HistoryRecord[] {
    try {
      const data = localStorage.getItem(this.STORAGE_KEY)
      return data ? JSON.parse(data) : []
    } catch (error) {
      console.error('读取历史记录失败:', error)
      return []
    }
  }

  /**
   * 清空历史记录
   */
  clearAllRecords(): void {
    try {
      localStorage.removeItem(this.STORAGE_KEY)
    } catch (error) {
      console.error('清空历史记录失败:', error)
    }
  }

  /**
   * 删除指定记录
   */
  deleteRecord(id: string): void {
    const records = this.getAllRecords()
    const filtered = records.filter(r => r.id !== id)

    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(filtered))
    } catch (error) {
      console.error('删除历史记录失败:', error)
    }
  }

  /**
   * 获取统计数据
   */
  getStatistics() {
    const records = this.getAllRecords()

    if (records.length === 0) {
      return null
    }

    const successRecords = records.filter(r => r.result.success)

    return {
      totalRuns: records.length,
      successRate: (successRecords.length / records.length * 100).toFixed(1),
      avgPathLength: (successRecords.reduce((sum, r) => sum + r.result.path_length, 0) / successRecords.length).toFixed(1),
      avgExpandedNodes: (successRecords.reduce((sum, r) => sum + r.result.expanded_nodes, 0) / successRecords.length).toFixed(0),
      avgExecutionTime: (successRecords.reduce((sum, r) => sum + r.result.execution_time, 0) / successRecords.length * 1000).toFixed(2)
    }
  }
}

export const historyService = new HistoryService()
