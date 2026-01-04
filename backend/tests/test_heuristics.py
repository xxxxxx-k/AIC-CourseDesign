"""
启发式函数性能对比测试
"""

import pytest
import time
from algorithms.core import Maze
from algorithms.astar import AStar
from models.schemas import Position, MazeConfig, AlgorithmConfig, HeuristicType, AlgorithmType


class TestHeuristicPerformance:
    """启发式函数性能测试"""
    
    @pytest.fixture
    def small_maze(self):
        """10x10小迷宫"""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        # 添加一些障碍物
        for i in range(2, 8):
            grid[5][i] = 1
        
        config = MazeConfig(
            rows=10,
            cols=10,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=9, y=9)
        )
        return Maze(config)
    
    @pytest.fixture
    def medium_maze(self):
        """30x30中等迷宫"""
        grid = [[0 for _ in range(30)] for _ in range(30)]
        # 创建迷宫结构
        for i in range(5, 25):
            grid[15][i] = 1
            grid[i][15] = 1
        grid[15][10] = 0  # 开口
        grid[20][15] = 0  # 开口
        
        config = MazeConfig(
            rows=30,
            cols=30,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=29, y=29)
        )
        return Maze(config)
    
    @pytest.fixture
    def large_maze(self):
        """50x50大迷宫"""
        grid = [[0 for _ in range(50)] for _ in range(50)]
        # 创建复杂迷宫
        for i in range(10, 40):
            if i % 10 != 5:  # 每隔10留一个缺口
                grid[25][i] = 1
                grid[i][25] = 1
        
        config = MazeConfig(
            rows=50,
            cols=50,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=49, y=49)
        )
        return Maze(config)
    
    def run_performance_test(self, maze, heuristic):
        """运行性能测试"""
        algo_config = AlgorithmConfig(
            algorithm=AlgorithmType.ASTAR,
            heuristic=heuristic
        )
        solver = AStar(maze, algo_config, return_steps=False)
        
        start_time = time.perf_counter()
        result = solver.solve()
        execution_time = time.perf_counter() - start_time
        
        return {
            'heuristic': heuristic.value,
            'success': result.success,
            'path_length': result.path_length,
            'expanded_nodes': result.expanded_nodes,
            'generated_nodes': result.generated_nodes,
            'execution_time': execution_time
        }
    
    def test_small_maze_performance(self, small_maze):
        """小迷宫性能对比"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        results = []
        for h in heuristics:
            result = self.run_performance_test(small_maze, h)
            results.append(result)
            print(f"\n{h.value}: 扩展节点={result['expanded_nodes']}, "
                  f"路径长度={result['path_length']}, "
                  f"时间={result['execution_time']:.6f}s")
        
        # 所有启发式函数都应该找到路径
        for r in results:
            assert r['success'] is True
    
    def test_medium_maze_performance(self, medium_maze):
        """中等迷宫性能对比"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        results = []
        for h in heuristics:
            result = self.run_performance_test(medium_maze, h)
            results.append(result)
            print(f"\n{h.value}: 扩展节点={result['expanded_nodes']}, "
                  f"路径长度={result['path_length']}, "
                  f"时间={result['execution_time']:.6f}s")
        
        # 验证所有启发式函数都能找到路径
        for r in results:
            assert r['success'] is True
    
    def test_large_maze_performance(self, large_maze):
        """大迷宫性能对比"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        results = []
        for h in heuristics:
            result = self.run_performance_test(large_maze, h)
            results.append(result)
            print(f"\n{h.value}: 扩展节点={result['expanded_nodes']}, "
                  f"路径长度={result['path_length']}, "
                  f"时间={result['execution_time']:.6f}s")
        
        # 验证所有启发式函数都能找到路径
        for r in results:
            assert r['success'] is True
    
    def test_heuristic_admissibility(self, small_maze):
        """测试启发式函数的可采纳性（路径最优性）"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        path_lengths = []
        for h in heuristics:
            result = self.run_performance_test(small_maze, h)
            path_lengths.append(result['path_length'])
        
        # 所有可采纳的启发式函数应该找到相同长度的最优路径
        # 或非常接近的路径长度
        min_length = min(path_lengths)
        for length in path_lengths:
            assert length <= min_length * 1.1  # 允许10%的差异
    
    def test_heuristic_efficiency(self, medium_maze):
        """测试启发式函数的效率（扩展节点数）"""
        heuristics = [
            HeuristicType.MANHATTAN,
            HeuristicType.EUCLIDEAN,
            HeuristicType.CHEBYSHEV,
            HeuristicType.DIAGONAL
        ]
        
        results = {}
        for h in heuristics:
            result = self.run_performance_test(medium_maze, h)
            results[h.value] = result['expanded_nodes']
        
        print(f"\n扩展节点数对比: {results}")
        
        # 启发式函数越准确，扩展的节点应该越少
        # 这里只验证都是合理的数量级
        for nodes in results.values():
            assert nodes < medium_maze.rows * medium_maze.cols  # 不应该扩展所有节点


class TestHeuristicAccuracy:
    """启发式函数准确性测试"""
    
    def test_manhattan_distance(self):
        """测试曼哈顿距离计算"""
        from algorithms.heuristics import get_heuristic
        
        manhattan = get_heuristic(HeuristicType.MANHATTAN)
        
        # 测试基本距离
        assert manhattan(Position(x=0, y=0), Position(x=3, y=4)) == 7
        assert manhattan(Position(x=5, y=5), Position(x=5, y=5)) == 0
        assert manhattan(Position(x=0, y=0), Position(x=10, y=10)) == 20
    
    def test_euclidean_distance(self):
        """测试欧几里得距离计算"""
        from algorithms.heuristics import get_heuristic
        import math
        
        euclidean = get_heuristic(HeuristicType.EUCLIDEAN)
        
        # 3-4-5直角三角形
        result = euclidean(Position(x=0, y=0), Position(x=3, y=4))
        assert abs(result - 5.0) < 0.001
        
        # 对角线
        result = euclidean(Position(x=0, y=0), Position(x=10, y=10))
        expected = math.sqrt(200)
        assert abs(result - expected) < 0.001
    
    def test_chebyshev_distance(self):
        """测试切比雪夫距离计算"""
        from algorithms.heuristics import get_heuristic
        
        chebyshev = get_heuristic(HeuristicType.CHEBYSHEV)
        
        # 切比雪夫距离是最大的坐标差
        assert chebyshev(Position(x=0, y=0), Position(x=3, y=4)) == 4
        assert chebyshev(Position(x=0, y=0), Position(x=10, y=5)) == 10
        assert chebyshev(Position(x=2, y=2), Position(x=2, y=2)) == 0
    
    def test_diagonal_distance(self):
        """测试对角距离计算"""
        from algorithms.heuristics import get_heuristic
        import math
        
        diagonal = get_heuristic(HeuristicType.DIAGONAL)
        
        # 对角距离考虑对角移动
        # D * max(dx, dy) + (D2 - D) * min(dx, dy)
        # D=1, D2=sqrt(2)
        result = diagonal(Position(x=0, y=0), Position(x=3, y=4))
        D = 1.0
        D2 = math.sqrt(2)
        dx, dy = 3, 4
        expected = D * max(dx, dy) + (D2 - D) * min(dx, dy)
        assert abs(result - expected) < 0.001


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])  # -s显示print输出
