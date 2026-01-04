"""
节点类定义
用于A*算法的节点表示
"""

from typing import Optional
from models.schemas import Position


class Node:
    """搜索节点"""
    
    def __init__(
        self,
        position: Position,
        g: float = 0.0,
        h: float = 0.0,
        parent: Optional['Node'] = None
    ):
        self.position = position
        self.g = g  # 起点到当前节点的实际代价
        self.h = h  # 当前节点到终点的启发值
        self.parent = parent  # 父节点
    
    @property
    def f(self) -> float:
        """计算f值: f = g + h"""
        return self.g + self.h
    
    def __lt__(self, other: 'Node') -> bool:
        """优先队列比较：f值小的优先"""
        return self.f < other.f
    
    def __eq__(self, other: 'Node') -> bool:
        """节点相等比较：位置相同"""
        if isinstance(other, Node):
            return self.position == other.position
        return False
    
    def __hash__(self):
        """节点哈希：基于位置"""
        return hash((self.position.x, self.position.y))
    
    def __repr__(self):
        return f"Node(pos=({self.position.x},{self.position.y}), f={self.f:.2f}, g={self.g:.2f}, h={self.h:.2f})"
