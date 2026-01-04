"""
A*算法核心实现
经典的启发式搜索算法
"""

import heapq
import time
from typing import List, Optional, Callable, Tuple
from collections import defaultdict

from algorithms.core import Node, Maze
from algorithms.heuristics import get_heuristic
from models.schemas import Position, SearchResult, SearchStep, AlgorithmConfig


class AStar:
    """A*算法实现"""
    
    def __init__(
        self,
        maze: Maze,
        algorithm_config: AlgorithmConfig,
        return_steps: bool = False
    ):
        """
        初始化A*算法
        
        Args:
            maze: 迷宫对象
            algorithm_config: 算法配置
            return_steps: 是否记录详细步骤
        """
        self.maze = maze
        self.config = algorithm_config
        self.return_steps = return_steps
        
        # 获取启发式函数
        self.heuristic = get_heuristic(algorithm_config.heuristic.value)
        self.weight = algorithm_config.weight
        
        # 启发式函数缓存（性能优化）
        self._heuristic_cache = {}
        
        # 统计信息
        self.expanded_nodes = 0
        self.generated_nodes = 0
        self.steps = [] if return_steps else None
    
    def _get_heuristic(self, pos: Position, goal: Position) -> float:
        """
        获取启发式函数值（带缓存）
        
        Args:
            pos: 当前位置
            goal: 目标位置
        
        Returns:
            启发式函数值
        """
        key = (pos.x, pos.y, goal.x, goal.y)
        if key not in self._heuristic_cache:
            self._heuristic_cache[key] = self.heuristic(pos, goal)
        return self._heuristic_cache[key]
    
    def solve(self) -> SearchResult:
        """
        执行A*算法求解
        
        Returns:
            SearchResult: 搜索结果
        """
        start_time = time.time()
        
        # 验证起点和终点
        if not self.maze.is_walkable(self.maze.start):
            return SearchResult(
                success=False,
                expanded_nodes=0,
                generated_nodes=0,
                execution_time=time.time() - start_time,
                message="起点不可通行"
            )
        
        if not self.maze.is_walkable(self.maze.end):
            return SearchResult(
                success=False,
                expanded_nodes=0,
                generated_nodes=0,
                execution_time=time.time() - start_time,
                message="终点不可通行"
            )
        
        # 执行搜索
        path = self._search()
        
        execution_time = time.time() - start_time
        
        if path:
            return SearchResult(
                success=True,
                path=path,
                path_length=len(path) - 1,  # 路径长度为步数（节点数-1）
                expanded_nodes=self.expanded_nodes,
                generated_nodes=self.generated_nodes,
                execution_time=execution_time,
                steps=self.steps,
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
                steps=self.steps,
                message="未找到可行路径"
            )
    
    def _search(self) -> Optional[List[Position]]:
        """
        核心搜索逻辑
        
        Returns:
            路径列表或None
        """
        # 初始化起始节点
        start_node = Node(
            position=self.maze.start,
            g=0,
            h=self._get_heuristic(self.maze.start, self.maze.end) * self.weight
        )
        
        # 开放列表（优先队列）
        open_list = []
        heapq.heappush(open_list, (start_node.f, id(start_node), start_node))
        
        # 封闭集合（已访问）
        closed_set = set()
        
        # g值记录
        g_score = defaultdict(lambda: float('inf'))
        g_score[self.maze.start] = 0
        
        # 节点映射（用于重构路径）
        node_map = {self.maze.start: start_node}
        
        self.generated_nodes += 1
        step_number = 0
        
        while open_list:
            # 取出f值最小的节点
            _, _, current = heapq.heappop(open_list)
            
            # 记录步骤
            if self.return_steps:
                self._record_step(
                    step_number,
                    current,
                    [n for _, _, n in open_list],
                    closed_set,
                    node_map
                )
                step_number += 1
            
            # 到达终点
            if current.position == self.maze.end:
                return self._reconstruct_path(current)
            
            # 标记为已访问
            closed_set.add(current.position)
            self.expanded_nodes += 1
            
            # 扩展邻居节点
            for neighbor_pos in self.maze.get_neighbors(current.position):
                # 跳过已访问的节点
                if neighbor_pos in closed_set:
                    continue
                
                # 计算新的g值
                tentative_g = current.g + self.maze.get_move_cost(
                    current.position, neighbor_pos
                )
                
                # 如果找到更好的路径
                if tentative_g < g_score[neighbor_pos]:
                    # 创建或更新邻居节点（使用缓存的启发式值）
                    h = self._get_heuristic(neighbor_pos, self.maze.end) * self.weight
                    neighbor = Node(
                        position=neighbor_pos,
                        g=tentative_g,
                        h=h,
                        parent=current
                    )
                    
                    g_score[neighbor_pos] = tentative_g
                    node_map[neighbor_pos] = neighbor
                    
                    # 加入开放列表
                    heapq.heappush(open_list, (neighbor.f, id(neighbor), neighbor))
                    self.generated_nodes += 1
        
        # 未找到路径
        return None
    
    def _reconstruct_path(self, node: Node) -> List[Position]:
        """
        重构路径
        
        Args:
            node: 目标节点
            
        Returns:
            路径列表（从起点到终点）
        """
        path = []
        current = node
        
        while current:
            path.append(current.position)
            current = current.parent
        
        return list(reversed(path))
    
    def _record_step(
        self,
        step_number: int,
        current: Node,
        open_nodes: List[Node],
        closed_set: set,
        node_map: dict
    ):
        """记录搜索步骤"""
        # 生成步骤描述
        description = self._generate_step_description(
            step_number, current, len(open_nodes), len(closed_set)
        )
        
        # 判断是否为关键步骤
        is_key_step = (
            step_number == 0 or  # 起始步骤
            current.position == self.maze.end or  # 找到终点
            len(open_nodes) == 0 or  # Open列表为空
            step_number % 10 == 0  # 每10步标记一次
        )
        
        step = SearchStep(
            step_number=step_number,
            current_node=current.position,
            open_list=[node.position for node in open_nodes],
            closed_list=list(closed_set),
            path=self._reconstruct_path(current),
            description=description,
            is_key_step=is_key_step
        )
        self.steps.append(step)
    
    def _generate_step_description(
        self,
        step_number: int,
        current: Node,
        open_count: int,
        closed_count: int
    ) -> str:
        """
        生成步骤描述
        
        Args:
            step_number: 步骤编号
            current: 当前节点
            open_count: Open列表节点数
            closed_count: Closed列表节点数
            
        Returns:
            步骤描述文本
        """
        if step_number == 0:
            return f"🚀 开始搜索：从起点 ({current.position.x}, {current.position.y}) 出发，目标是 ({self.maze.end.x}, {self.maze.end.y})"
        
        if current.position == self.maze.end:
            return f"🎯 找到终点！路径长度: {len(self._reconstruct_path(current)) - 1} 步"
        
        # 计算距离终点的距离
        distance_to_goal = self._get_heuristic(current.position, self.maze.end)
        
        description = f"📍 步骤 {step_number}: 探索节点 ({current.position.x}, {current.position.y}) | "
        description += f"f={current.f:.1f} (g={current.g:.1f} + h={current.h:.1f}) | "
        description += f"距终点约 {distance_to_goal:.1f} | "
        description += f"Open: {open_count}, Closed: {closed_count}"
        
        return description
