"""
双向A*算法实现
同时从起点和终点进行搜索，在中间相遇时停止
"""

import heapq
import time
from typing import Optional, List, Dict, Set
from collections import defaultdict

from algorithms.core import Node, Maze
from algorithms.heuristics import get_heuristic
from models.schemas import (
    Position, 
    SearchResult, 
    SearchStep,
    AlgorithmConfig
)


class BidirectionalAStar:
    """双向A*算法"""
    
    def __init__(self, maze: Maze, config: AlgorithmConfig, return_steps: bool = False):
        """
        初始化双向A*算法
        
        Args:
            maze: 迷宫对象
            config: 算法配置
            return_steps: 是否返回详细步骤
        """
        self.maze = maze
        self.config = config
        self.return_steps = return_steps
        self.heuristic = get_heuristic(config.heuristic)
        
        # 启发式函数缓存（性能优化）
        self._heuristic_cache_forward = {}
        self._heuristic_cache_backward = {}
        
        # 统计信息
        self.expanded_nodes = 0
        self.generated_nodes = 0
        self.steps: List[SearchStep] = []
        self.step_counter = 0
        
        # 保存open和closed列表的引用，用于记录步骤
        self.open_forward_list = []
        self.closed_forward_set = set()
        self.open_backward_list = []
        self.closed_backward_set = set()
    
    def _get_heuristic_forward(self, pos: Position) -> float:
        """获取前向搜索的启发式值（带缓存）"""
        key = (pos.x, pos.y)
        if key not in self._heuristic_cache_forward:
            self._heuristic_cache_forward[key] = self.heuristic(pos, self.maze.end)
        return self._heuristic_cache_forward[key]
    
    def _get_heuristic_backward(self, pos: Position) -> float:
        """获取后向搜索的启发式值（带缓存）"""
        key = (pos.x, pos.y)
        if key not in self._heuristic_cache_backward:
            self._heuristic_cache_backward[key] = self.heuristic(pos, self.maze.start)
        return self._heuristic_cache_backward[key]
    
    def solve(self) -> SearchResult:
        """
        求解迷宫路径
        
        Returns:
            搜索结果
        """
        start_time = time.time()
        
        # 验证起点和终点
        if not self.maze.is_walkable(self.maze.start):
            return SearchResult(
                success=False,
                path=[],
                path_length=0,
                expanded_nodes=0,
                generated_nodes=0,
                execution_time=0,
                message="起点不可通行"
            )
        
        if not self.maze.is_walkable(self.maze.end):
            return SearchResult(
                success=False,
                path=[],
                path_length=0,
                expanded_nodes=0,
                generated_nodes=0,
                execution_time=0,
                message="终点不可通行"
            )
        
        # 执行双向搜索
        path = self._bidirectional_search()
        
        execution_time = time.time() - start_time
        
        if path:
            return SearchResult(
                success=True,
                path=path,
                path_length=len(path) - 1,
                expanded_nodes=self.expanded_nodes,
                generated_nodes=self.generated_nodes,
                execution_time=execution_time,
                steps=self.steps if self.return_steps else None,
                message="成功找到路径"
            )
        else:
            return SearchResult(
                success=False,
                path=[],
                path_length=0,
                expanded_nodes=self.expanded_nodes,
                generated_nodes=self.generated_nodes,
                execution_time=execution_time,
                steps=self.steps if self.return_steps else None,
                message="未找到可行路径"
            )
    
    def _bidirectional_search(self) -> Optional[List[Position]]:
        """
        双向A*搜索
        
        Returns:
            路径节点列表，如果未找到则返回None
        """
        # 前向搜索（从起点到终点）
        open_forward = []
        closed_forward: Set[Position] = set()
        g_forward: Dict[Position, float] = defaultdict(lambda: float('inf'))
        parent_forward: Dict[Position, Optional[Position]] = {}
        
        # 后向搜索（从终点到起点）
        open_backward = []
        closed_backward: Set[Position] = set()
        g_backward: Dict[Position, float] = defaultdict(lambda: float('inf'))
        parent_backward: Dict[Position, Optional[Position]] = {}
        
        # 保存引用用于记录步骤
        self.open_forward_list = open_forward
        self.closed_forward_set = closed_forward
        self.open_backward_list = open_backward
        self.closed_backward_set = closed_backward
        
        # 初始化起点
        start_node = Node(
            position=self.maze.start,
            g=0,
            h=self._get_heuristic_forward(self.maze.start)
        )
        g_forward[self.maze.start] = 0
        parent_forward[self.maze.start] = None
        heapq.heappush(open_forward, (start_node.f, id(start_node), start_node))
        self.generated_nodes += 1
        
        # 初始化终点
        end_node = Node(
            position=self.maze.end,
            g=0,
            h=self._get_heuristic_backward(self.maze.end)
        )
        g_backward[self.maze.end] = 0
        parent_backward[self.maze.end] = None
        heapq.heappush(open_backward, (end_node.f, id(end_node), end_node))
        self.generated_nodes += 1
        
        # 记录最短路径长度
        mu = float('inf')  # 当前找到的最短路径长度
        meeting_point = None  # 相遇点
        
        while open_forward and open_backward:
            # 如果找到的路径已经足够好，停止搜索
            if open_forward and open_backward:
                min_f_forward = open_forward[0][0]
                min_f_backward = open_backward[0][0]
                if min_f_forward + min_f_backward >= mu:
                    break
            
            # 扩展前向节点
            if open_forward:
                current_f, _, current = heapq.heappop(open_forward)
                
                if current.position in closed_forward:
                    continue
                
                closed_forward.add(current.position)
                self.expanded_nodes += 1
                
                # 记录步骤
                if self.return_steps:
                    self._record_step(current, "forward")
                
                # 检查是否与后向搜索相遇
                if current.position in closed_backward:
                    total_cost = g_forward[current.position] + g_backward[current.position]
                    if total_cost < mu:
                        mu = total_cost
                        meeting_point = current.position
                
                # 扩展邻居
                for neighbor_pos in self.maze.get_neighbors(
                    current.position, 
                    self.config.allow_diagonal
                ):
                    if neighbor_pos in closed_forward:
                        continue
                    
                    move_cost = self.maze.get_move_cost(current.position, neighbor_pos)
                    tentative_g = g_forward[current.position] + move_cost
                    
                    if tentative_g < g_forward[neighbor_pos]:
                        g_forward[neighbor_pos] = tentative_g
                        parent_forward[neighbor_pos] = current.position
                        
                        h = self._get_heuristic_forward(neighbor_pos)
                        neighbor_node = Node(
                            position=neighbor_pos,
                            g=tentative_g,
                            h=h,
                            parent=current
                        )
                        
                        heapq.heappush(open_forward, (neighbor_node.f, id(neighbor_node), neighbor_node))
                        self.generated_nodes += 1
            
            # 扩展后向节点
            if open_backward:
                current_f, _, current = heapq.heappop(open_backward)
                
                if current.position in closed_backward:
                    continue
                
                closed_backward.add(current.position)
                self.expanded_nodes += 1
                
                # 记录步骤
                if self.return_steps:
                    self._record_step(current, "backward")
                
                # 检查是否与前向搜索相遇
                if current.position in closed_forward:
                    total_cost = g_forward[current.position] + g_backward[current.position]
                    if total_cost < mu:
                        mu = total_cost
                        meeting_point = current.position
                
                # 扩展邻居
                for neighbor_pos in self.maze.get_neighbors(
                    current.position,
                    self.config.allow_diagonal
                ):
                    if neighbor_pos in closed_backward:
                        continue
                    
                    move_cost = self.maze.get_move_cost(current.position, neighbor_pos)
                    tentative_g = g_backward[current.position] + move_cost
                    
                    if tentative_g < g_backward[neighbor_pos]:
                        g_backward[neighbor_pos] = tentative_g
                        parent_backward[neighbor_pos] = current.position
                        
                        h = self._get_heuristic_backward(neighbor_pos)
                        neighbor_node = Node(
                            position=neighbor_pos,
                            g=tentative_g,
                            h=h,
                            parent=current
                        )
                        
                        heapq.heappush(open_backward, (neighbor_node.f, id(neighbor_node), neighbor_node))
                        self.generated_nodes += 1
        
        # 重构路径
        if meeting_point:
            return self._reconstruct_path(meeting_point, parent_forward, parent_backward)
        
        return None
    
    def _reconstruct_path(
        self,
        meeting_point: Position,
        parent_forward: Dict[Position, Optional[Position]],
        parent_backward: Dict[Position, Optional[Position]]
    ) -> List[Position]:
        """
        从相遇点重构完整路径
        
        Args:
            meeting_point: 前向和后向搜索的相遇点
            parent_forward: 前向搜索的父节点映射
            parent_backward: 后向搜索的父节点映射
            
        Returns:
            完整路径
        """
        # 从起点到相遇点的路径
        forward_path = []
        current = meeting_point
        while current is not None:
            forward_path.append(current)
            current = parent_forward.get(current)
        forward_path.reverse()
        
        # 从相遇点到终点的路径
        backward_path = []
        current = parent_backward.get(meeting_point)
        while current is not None:
            backward_path.append(current)
            current = parent_backward.get(current)
        
        # 合并路径
        return forward_path + backward_path
    
    def _record_step(self, current: Node, direction: str):
        """
        记录搜索步骤
        
        Args:
            current: 当前节点
            direction: 搜索方向（"forward" 或 "backward"）
        """
        # 从堆中提取位置列表
        if direction == "forward":
            open_list = [node.position for _, _, node in self.open_forward_list]
            closed_list = list(self.closed_forward_set)
        else:
            open_list = [node.position for _, _, node in self.open_backward_list]
            closed_list = list(self.closed_backward_set)
        
        # 生成步骤描述
        description = self._generate_step_description(
            self.step_counter, current, direction, len(open_list), len(closed_list)
        )
        
        # 判断是否为关键步骤
        is_key_step = (
            self.step_counter == 0 or  # 第一步
            self.step_counter == 1 or  # 第二步（方向切换）
            len(open_list) == 0 or  # Open列表为空
            self.step_counter % 10 == 0  # 每10步标记一次
        )
        
        step = SearchStep(
            step_number=self.step_counter,
            current_node=current.position,
            open_list=open_list,
            closed_list=closed_list,
            path=[],
            description=description,
            is_key_step=is_key_step
        )
        self.steps.append(step)
        self.step_counter += 1
    
    def _generate_step_description(
        self,
        step_number: int,
        current: Node,
        direction: str,
        open_count: int,
        closed_count: int
    ) -> str:
        """
        生成步骤描述
        
        Args:
            step_number: 步骤编号
            current: 当前节点
            direction: 搜索方向
            open_count: Open列表节点数
            closed_count: Closed列表节点数
            
        Returns:
            步骤描述文本
        """
        direction_icon = "➡️" if direction == "forward" else "⬅️"
        direction_text = "前向搜索（从起点）" if direction == "forward" else "后向搜索（从终点）"
        
        if step_number == 0:
            return f"🚀 双向A*搜索启动：同时从起点和终点开始搜索"
        
        if step_number == 1:
            return f"{direction_icon} 切换到{direction_text}"
        
        target = self.maze.end if direction == "forward" else self.maze.start
        distance = self.heuristic(current.position, target)
        
        description = f"{direction_icon} 步骤 {step_number} ({direction_text}): "
        description += f"探索 ({current.position.x}, {current.position.y}) | "
        description += f"f={current.f:.1f} | "
        description += f"距目标约 {distance:.1f} | "
        description += f"Open: {open_count}, Closed: {closed_count}"
        
        return description
