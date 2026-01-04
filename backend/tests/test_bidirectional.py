"""
双向A*算法测试
"""

import pytest
from algorithms.core import Maze
from algorithms.astar import BidirectionalAStar, AStar
from models.schemas import Position, MazeConfig, AlgorithmConfig, HeuristicType, AlgorithmType


class TestBidirectionalAStar:
    """双向A*算法测试类"""
    
    @pytest.fixture
    def simple_maze(self):
        """创建简单迷宫"""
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
    def large_maze(self):
        """创建大迷宫"""
        size = 20
        grid = [[0 for _ in range(size)] for _ in range(size)]
        # 添加一些障碍物
        for i in range(5, 15):
            grid[10][i] = 1
            grid[i][10] = 1
        grid[10][9] = 0  # 留一个通道
        
        config = MazeConfig(
            rows=size,
            cols=size,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=size-1, y=size-1)
        )
        return Maze(config)
    
    def test_bidirectional_solve_simple(self, simple_maze):
        """测试双向A*求解简单迷宫"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.BIDIRECTIONAL_ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = BidirectionalAStar(simple_maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is True
        assert len(result.path) > 0
        assert result.path[0] == simple_maze.start
        assert result.path[-1] == simple_maze.end
    
    def test_bidirectional_vs_standard(self, large_maze):
        """对比双向A*与标准A*的性能"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        
        # 标准A*
        standard_solver = AStar(large_maze, algo_config, return_steps=False)
        standard_result = standard_solver.solve()
        
        # 双向A*
        bidirectional_solver = BidirectionalAStar(large_maze, algo_config, return_steps=False)
        bidirectional_result = bidirectional_solver.solve()
        
        # 两者都应该找到路径
        assert standard_result.success is True
        assert bidirectional_result.success is True
        
        # 路径长度应该相同或非常接近
        assert abs(standard_result.path_length - bidirectional_result.path_length) <= 1
        
        # 双向A*扩展的节点应该更少
        print(f"\n标准A*扩展节点: {standard_result.expanded_nodes}")
        print(f"双向A*扩展节点: {bidirectional_result.expanded_nodes}")
        print(f"节点减少: {standard_result.expanded_nodes - bidirectional_result.expanded_nodes}")
        
        # 在大迷宫中，双向搜索通常扩展更少的节点
        # 注意：这不是绝对的，取决于迷宫结构
        # 这里只验证双向算法能正常工作
    
    def test_bidirectional_all_heuristics(self, simple_maze):
        """测试双向A*使用所有启发式函数"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        for heuristic in heuristics:
            algo_config = AlgorithmConfig(
                algorithm=AlgorithmType.BIDIRECTIONAL_ASTAR,
                heuristic=heuristic
            )
            solver = BidirectionalAStar(simple_maze, algo_config, return_steps=False)
            result = solver.solve()
            
            assert result.success is True
            assert len(result.path) > 0
    
    def test_bidirectional_with_diagonal(self, simple_maze):
        """测试双向A*使用对角移动"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.BIDIRECTIONAL_ASTAR,
            heuristic=HeuristicType.DIAGONAL,
            allow_diagonal=True
        )
        solver = BidirectionalAStar(simple_maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is True
        assert len(result.path) > 0
    
    def test_bidirectional_impossible_maze(self):
        """测试双向A*处理无解迷宫"""
        grid = [
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 1],  # 完全分隔
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        config = MazeConfig(
            rows=5,
            cols=5,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        maze = Maze(config)
        
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.BIDIRECTIONAL_ASTAR,
            heuristic=HeuristicType.MANHATTAN
        )
        solver = BidirectionalAStar(maze, algo_config, return_steps=False)
        result = solver.solve()
        
        assert result.success is False
        assert len(result.path) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
