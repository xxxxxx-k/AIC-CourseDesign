"""
A*算法单元测试
"""

import pytest
from algorithms.core import Maze, Node
from algorithms.astar import AStar
from models.schemas import Position, MazeConfig, AlgorithmConfig, HeuristicType, AlgorithmType


class TestAStar:
    """A*算法测试类"""
    
    @pytest.fixture
    def simple_maze(self):
        """创建简单的5x5迷宫"""
        grid = [
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        config = MazeConfig(
            rows=5,
            cols=5,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=4, y=4)
        )
        return Maze(config)
    
    @pytest.fixture
    def impossible_maze(self):
        """创建无解迷宫"""
        grid = [
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 1],  # 完全分隔上下
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        config = MazeConfig(
            rows=5,
            cols=5,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)  # 无法到达，被墙壁完全分隔
        )
        return Maze(config)
    
    def test_solve_simple_maze(self, simple_maze):
        """测试求解简单迷宫"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = AStar(simple_maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is True
        assert len(result.path) > 0
        assert result.path[0] == simple_maze.start
        assert result.path[-1] == simple_maze.end
        assert result.expanded_nodes > 0
        assert result.execution_time >= 0  # 执行时间可能非常快
    
    def test_solve_impossible_maze(self, impossible_maze):
        """测试无解迷宫"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = AStar(impossible_maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is False
        assert len(result.path) == 0
        assert "未找到" in result.message  # 消息可能变化，只检查关键词
    
    def test_all_heuristics(self, simple_maze):
        """测试所有启发式函数"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        for heuristic in heuristics:
            algo_config = AlgorithmConfig(
                algorithm=AlgorithmType.ASTAR,
                heuristic=heuristic
            )
            solver = AStar(simple_maze, algo_config, return_steps=False)
            result = solver.solve()
            
            assert result.success is True
            assert len(result.path) > 0
    
    def test_return_steps(self, simple_maze):
        """测试返回详细步骤"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = AStar(simple_maze, algo_config, return_steps=True)
        result = solver.solve()
        
        assert result.success is True
        assert result.steps is not None
        assert len(result.steps) > 0
        
        # 验证步骤结构
        for step in result.steps:
            assert hasattr(step, 'step_number')
            assert hasattr(step, 'current_node')
            assert hasattr(step, 'open_list')
            assert hasattr(step, 'closed_list')
    
    def test_diagonal_movement(self):
        """测试对角移动"""
        grid = [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0],
        ]
        config = MazeConfig(
            rows=3,
            cols=3,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        maze = Maze(config)
        
        # 允许对角移动
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.DIAGONAL,
            allow_diagonal=True
        )
        solver = AStar(maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is True
        # 对角移动应该能找到更短的路径
        # 注意：中间有墙壁，需要绕过
        assert len(result.path) <= 5
    
    def test_start_end_validation(self, simple_maze):
        """测试起点终点验证"""
        # 将起点设为墙壁
        simple_maze.grid[0][0] = 1
        
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = AStar(simple_maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is False
        assert "起点" in result.message or "终点" in result.message


class TestNode:
    """节点类测试"""
    
    def test_node_creation(self):
        """测试节点创建"""
        pos = Position(x=1, y=2)
        node = Node(pos, g=1.0, h=2.0)
        
        assert node.position == pos
        assert node.g == 1.0
        assert node.h == 2.0
        assert node.f == 3.0
        assert node.parent is None
    
    def test_node_comparison(self):
        """测试节点比较"""
        pos1 = Position(x=1, y=1)
        pos2 = Position(x=2, y=2)
        
        node1 = Node(pos1, g=1.0, h=1.0)  # f=2.0
        node2 = Node(pos2, g=1.5, h=1.5)  # f=3.0
        
        assert node1 < node2  # node1的f值更小
    
    def test_node_equality(self):
        """测试节点相等性"""
        pos = Position(x=1, y=1)
        node1 = Node(pos, g=1.0, h=1.0)
        node2 = Node(pos, g=2.0, h=2.0)
        
        assert node1 == node2  # 位置相同即相等
    
    def test_node_hash(self):
        """测试节点哈希"""
        pos1 = Position(x=1, y=1)
        pos2 = Position(x=1, y=1)
        
        node1 = Node(pos1)
        node2 = Node(pos2)
        
        # 相同位置的节点应该有相同的哈希值
        assert hash(node1) == hash(node2)
        
        # 可以作为字典的键
        node_dict = {node1: "value1"}
        node_dict[node2] = "value2"
        assert len(node_dict) == 1  # 相同位置的节点只有一个键


class TestMaze:
    """迷宫类测试"""
    
    @pytest.fixture
    def test_maze(self):
        """创建测试迷宫"""
        grid = [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0],
        ]
        config = MazeConfig(
            rows=3,
            cols=3,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        return Maze(config)
    
    def test_is_valid_position(self, test_maze):
        """测试位置有效性检查"""
        assert test_maze.is_valid_position(Position(x=0, y=0)) is True
        assert test_maze.is_valid_position(Position(x=2, y=2)) is True
        # 注意：由于Position使用Pydantic验证，负数会在创建时报错
        # 这里测试边界值
        assert test_maze.is_valid_position(Position(x=0, y=2)) is True
        assert test_maze.is_valid_position(Position(x=2, y=0)) is True
    
    def test_is_walkable(self, test_maze):
        """测试可通行性检查"""
        assert test_maze.is_walkable(Position(x=0, y=0)) is True  # 起点
        assert test_maze.is_walkable(Position(x=1, y=1)) is False  # 墙壁
        assert test_maze.is_walkable(Position(x=2, y=2)) is True  # 终点
        assert test_maze.is_walkable(Position(x=3, y=3)) is False  # 越界
    
    def test_get_neighbors_no_diagonal(self, test_maze):
        """测试获取邻居（不允许对角）"""
        neighbors = test_maze.get_neighbors(Position(x=1, y=0), allow_diagonal=False)
        
        # 应该有3个邻居：上、下、左、右（但上越界，中间是墙）
        assert len(neighbors) == 2  # 左(0,0)和右(2,0)
        assert Position(x=0, y=0) in neighbors
        assert Position(x=2, y=0) in neighbors
    
    def test_get_neighbors_with_diagonal(self, test_maze):
        """测试获取邻居（允许对角）"""
        neighbors = test_maze.get_neighbors(Position(x=0, y=0), allow_diagonal=True)
        
        # 从(0,0)出发，应该有右和下两个正交邻居，没有对角邻居（因为(1,1)是墙）
        assert len(neighbors) == 2
    
    def test_get_move_cost(self, test_maze):
        """测试移动代价"""
        # 水平移动
        cost_h = test_maze.get_move_cost(Position(x=0, y=0), Position(x=1, y=0))
        assert cost_h == 1.0
        
        # 垂直移动
        cost_v = test_maze.get_move_cost(Position(x=0, y=0), Position(x=0, y=1))
        assert cost_v == 1.0
        
        # 对角移动
        cost_d = test_maze.get_move_cost(Position(x=0, y=0), Position(x=1, y=1))
        assert abs(cost_d - 1.414) < 0.001  # 允许浮点误差


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
