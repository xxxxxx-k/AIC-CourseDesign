"""
实时求解服务
支持WebSocket逐步推送搜索过程
"""

import asyncio
from typing import Callable, Awaitable, Optional
from algorithms.core import Maze
from algorithms.astar import AStar, BidirectionalAStar
from models.schemas import (
    SolveRequest,
    SearchResult,
    AlgorithmType,
    SearchStep
)


class RealtimeSolver:
    """实时求解器，支持步骤回调"""
    
    def __init__(
        self,
        request: SolveRequest,
        step_callback: Optional[Callable[[SearchStep], Awaitable[None]]] = None,
        progress_callback: Optional[Callable[[float, str], Awaitable[None]]] = None
    ):
        """
        初始化实时求解器
        
        Args:
            request: 求解请求
            step_callback: 步骤回调函数
            progress_callback: 进度回调函数
        """
        self.request = request
        self.step_callback = step_callback
        self.progress_callback = progress_callback
        self.maze = Maze(request.maze)
        
    async def solve(self) -> SearchResult:
        """
        执行求解，并通过回调推送进度
        
        Returns:
            搜索结果
        """
        # 选择算法
        if self.request.algorithm.algorithm == AlgorithmType.ASTAR:
            solver = AStar(self.maze, self.request.algorithm, return_steps=True)
        elif self.request.algorithm.algorithm == AlgorithmType.BIDIRECTIONAL_ASTAR:
            solver = BidirectionalAStar(self.maze, self.request.algorithm, return_steps=True)
        else:
            solver = AStar(self.maze, self.request.algorithm, return_steps=True)
        
        # 发送开始进度
        if self.progress_callback:
            await self.progress_callback(0, "开始搜索...")
        
        # 在后台线程执行求解（避免阻塞事件循环）
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, solver.solve)
        
        # 如果有步骤数据，逐步推送
        if result.steps and self.step_callback:
            total_steps = len(result.steps)
            
            for i, step in enumerate(result.steps):
                # 发送步骤
                await self.step_callback(step)
                
                # 更新进度
                if self.progress_callback:
                    progress = ((i + 1) / total_steps) * 100
                    await self.progress_callback(
                        progress,
                        f"搜索中... {i + 1}/{total_steps}"
                    )
                
                # 控制推送速度，避免过快
                await asyncio.sleep(0.01)
        
        # 发送完成进度
        if self.progress_callback:
            status = "找到路径" if result.success else "未找到路径"
            await self.progress_callback(100, f"搜索完成：{status}")
        
        return result


async def solve_with_realtime_updates(
    request: SolveRequest,
    step_callback: Optional[Callable[[SearchStep], Awaitable[None]]] = None,
    progress_callback: Optional[Callable[[float, str], Awaitable[None]]] = None
) -> SearchResult:
    """
    实时求解迷宫，支持步骤和进度回调
    
    Args:
        request: 求解请求
        step_callback: 步骤回调函数
        progress_callback: 进度回调函数
        
    Returns:
        搜索结果
    """
    solver = RealtimeSolver(request, step_callback, progress_callback)
    return await solver.solve()
