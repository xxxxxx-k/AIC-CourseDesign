"""
求解服务
提供路径求解、算法对比等功能
"""

from typing import List
from models.schemas import (
    SolveRequest,
    SearchResult,
    CompareRequest,
    ComparisonResult,
    AlgorithmType
)
from algorithms.core import Maze
from algorithms.astar import AStar, BidirectionalAStar


def solve_maze(request: SolveRequest) -> SearchResult:
    """
    求解迷宫路径
    
    Args:
        request: 求解请求
        
    Returns:
        搜索结果
    """
    maze = Maze(request.maze)
    
    # 根据算法类型选择求解器
    if request.algorithm.algorithm == AlgorithmType.ASTAR:
        solver = AStar(maze, request.algorithm, request.return_steps)
    elif request.algorithm.algorithm == AlgorithmType.BIDIRECTIONAL_ASTAR:
        solver = BidirectionalAStar(maze, request.algorithm, request.return_steps)
    # TODO: 实现其他算法变体
    # elif request.algorithm.algorithm == AlgorithmType.WEIGHTED_ASTAR:
    #     solver = WeightedAStar(maze, request.algorithm, request.return_steps)
    else:
        # 默认使用A*
        solver = AStar(maze, request.algorithm, request.return_steps)
    
    return solver.solve()


def compare_algorithms(request: CompareRequest) -> List[ComparisonResult]:
    """
    对比多种算法
    
    Args:
        request: 对比请求
        
    Returns:
        对比结果列表
    """
    results = []
    
    for algo_config in request.algorithms:
        solve_request = SolveRequest(
            maze=request.maze,
            algorithm=algo_config,
            return_steps=False  # 对比时不返回详细步骤
        )
        
        result = solve_maze(solve_request)
        
        comparison = ComparisonResult(
            algorithm=algo_config.algorithm.value,
            heuristic=algo_config.heuristic.value,
            result=result
        )
        results.append(comparison)
    
    return results
