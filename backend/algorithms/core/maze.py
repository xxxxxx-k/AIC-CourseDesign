"""
迷宫类定义
提供迷宫操作的基础方法
"""

from typing import List, Tuple
from models.schemas import Position, MazeConfig


class Maze:
    """迷宫"""
    
    def __init__(self, config: MazeConfig):
        self.rows = config.rows
        self.cols = config.cols
        self.grid = config.grid
        self.start = config.start
        self.end = config.end
    
    def is_valid_position(self, pos: Position) -> bool:
        """检查位置是否有效（在边界内）"""
        return 0 <= pos.x < self.cols and 0 <= pos.y < self.rows
    
    def is_walkable(self, pos: Position) -> bool:
        """检查位置是否可通行（不是墙壁）"""
        if not self.is_valid_position(pos):
            return False
        return self.grid[pos.y][pos.x] == 0
    
    def get_neighbors(self, pos: Position, allow_diagonal: bool = False) -> List[Position]:
        """
        获取邻居节点
        
        Args:
            pos: 当前位置
            allow_diagonal: 是否允许斜向移动
            
        Returns:
            邻居位置列表
        """
        neighbors = []
        
        # 四个方向：上下左右
        directions = [
            (0, -1),  # 上
            (0, 1),   # 下
            (-1, 0),  # 左
            (1, 0),   # 右
        ]
        
        # 如果允许斜向移动，添加四个对角方向
        if allow_diagonal:
            directions.extend([
                (-1, -1),  # 左上
                (1, -1),   # 右上
                (-1, 1),   # 左下
                (1, 1),    # 右下
            ])
        
        for dx, dy in directions:
            new_x = pos.x + dx
            new_y = pos.y + dy
            
            # 先检查边界，再创建Position对象
            if 0 <= new_x < self.cols and 0 <= new_y < self.rows:
                new_pos = Position(x=new_x, y=new_y)
                if self.is_walkable(new_pos):
                    neighbors.append(new_pos)
        
        return neighbors
    
    def get_move_cost(self, from_pos: Position, to_pos: Position) -> float:
        """
        计算移动代价
        
        Args:
            from_pos: 起始位置
            to_pos: 目标位置
            
        Returns:
            移动代价
        """
        # 水平或垂直移动代价为1
        if from_pos.x == to_pos.x or from_pos.y == to_pos.y:
            return 1.0
        # 对角移动代价为√2
        else:
            return 1.414
    
    def __repr__(self):
        return f"Maze({self.rows}x{self.cols}, start={self.start}, end={self.end})"
