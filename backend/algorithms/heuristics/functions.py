"""
启发式函数集合
提供多种距离计算方法
"""

import math
from models.schemas import Position


def manhattan(pos1: Position, pos2: Position) -> float:
    """
    曼哈顿距离（Manhattan Distance）
    适用于四方向移动（上下左右）
    
    公式: |x1 - x2| + |y1 - y2|
    """
    return abs(pos1.x - pos2.x) + abs(pos1.y - pos2.y)


def euclidean(pos1: Position, pos2: Position) -> float:
    """
    欧几里得距离（Euclidean Distance）
    直线距离，适用于任意角度移动
    
    公式: sqrt((x1-x2)^2 + (y1-y2)^2)
    """
    return math.sqrt((pos1.x - pos2.x) ** 2 + (pos1.y - pos2.y) ** 2)


def chebyshev(pos1: Position, pos2: Position) -> float:
    """
    切比雪夫距离（Chebyshev Distance）
    适用于八方向移动（包括对角线）
    
    公式: max(|x1-x2|, |y1-y2|)
    """
    return max(abs(pos1.x - pos2.x), abs(pos1.y - pos2.y))


def diagonal(pos1: Position, pos2: Position) -> float:
    """
    对角线距离（Diagonal Distance）
    改进的欧几里得距离，考虑对角移动
    
    公式: dx + dy + (sqrt(2) - 2) * min(dx, dy)
    其中 dx = |x1-x2|, dy = |y1-y2|
    """
    dx = abs(pos1.x - pos2.x)
    dy = abs(pos1.y - pos2.y)
    return dx + dy + (math.sqrt(2) - 2) * min(dx, dy)


# 启发式函数映射表
HEURISTIC_FUNCTIONS = {
    "manhattan": manhattan,
    "euclidean": euclidean,
    "chebyshev": chebyshev,
    "diagonal": diagonal
}


def get_heuristic(name: str):
    """
    根据名称获取启发式函数
    
    Args:
        name: 函数名称
        
    Returns:
        启发式函数
        
    Raises:
        ValueError: 如果函数名称不存在
    """
    if name not in HEURISTIC_FUNCTIONS:
        raise ValueError(
            f"未知的启发式函数: {name}. "
            f"可选项: {', '.join(HEURISTIC_FUNCTIONS.keys())}"
        )
    return HEURISTIC_FUNCTIONS[name]
