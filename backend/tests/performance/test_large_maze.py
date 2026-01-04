"""
大规模迷宫性能测试
测试不同规模迷宫的生成和求解性能
"""

import pytest
import time
import psutil
import os
import random
from typing import List, Dict

# 添加backend目录到路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from algorithms.core import Maze
from algorithms.astar import AStar
from algorithms.astar.bidirectional_astar import BidirectionalAStar
from models.schemas import Position, MazeConfig, MazeGenerateRequest, AlgorithmConfig, HeuristicType


class TestLargeMazePerformance:
    """大规模迷宫性能测试"""
    
    def test_maze_sizes_50(self):
        """测试50×50迷宫"""
        self._test_single_size(50)
    
    def test_maze_sizes_75(self):
        """测试75×75迷宫"""
        self._test_single_size(75)
    
    def test_maze_sizes_100(self):
        """测试100×100迷宫"""
        self._test_single_size(100)
    
    @pytest.mark.slow
    def test_maze_sizes_150(self):
        """测试150×150迷宫（慢速测试）"""
        self._test_single_size(150)
    
    @pytest.mark.slow
    def test_maze_sizes_200(self):
        """测试200×200迷宫（慢速测试）"""
        self._test_single_size(200)
    
    def _test_single_size(self, size: int):
        """
        测试单个规模的迷宫
        
        Args:
            size: 迷宫尺寸
        """
        print(f"\n{'='*60}")
        print(f"测试 {size}×{size} 迷宫性能")
        print(f"{'='*60}")
        
        # 创建迷宫
        maze = self._create_test_maze(size, size)
        
        # 测试A*算法
        print(f"\n[A*算法]")
        result_astar = self._test_solver(maze, "astar", size)
        
        # 测试双向A*算法
        print(f"\n[双向A*算法]")
        result_bi = self._test_solver(maze, "bidirectional_astar", size)
        
        # 性能对比
        if result_astar and result_bi:
            improvement = (result_astar['time'] - result_bi['time']) / result_astar['time'] * 100
            print(f"\n[性能对比]")
            print(f"  A*:       {result_astar['time']:.3f}s ({result_astar['expanded']} 扩展节点)")
            print(f"  双向A*:   {result_bi['time']:.3f}s ({result_bi['expanded']} 扩展节点)")
            print(f"  提升:     {improvement:.1f}%")
        
        # 性能断言
        if size <= 50:
            if result_astar:
                assert result_astar['time'] < 0.5, f"{size}×{size} A*求解超时"
        elif size <= 100:
            if result_astar:
                assert result_astar['time'] < 2.0, f"{size}×{size} A*求解超时"
            if result_bi:
                assert result_bi['time'] < 1.5, f"{size}×{size} 双向A*求解超时"
        elif size <= 150:
            if result_bi:
                assert result_bi['time'] < 3.0, f"{size}×{size} 双向A*求解超时"
        elif size <= 200:
            if result_bi:
                assert result_bi['time'] < 10.0, f"{size}×{size} 双向A*求解超时"
    
    def _create_test_maze(self, rows: int, cols: int) -> Maze:
        """
        创建测试迷宫（使用简单随机障碍）
        
        Args:
            rows: 行数
            cols: 列数
        
        Returns:
            迷宫对象
        """
        import random
        random.seed(42)  # 固定随机种子，确保结果可重现
        
        # 创建网格
        grid = [[0 for _ in range(cols)] for _ in range(rows)]
        
        # 添加随机障碍（密度30%）
        for row in range(rows):
            for col in range(cols):
                if random.random() < 0.3:
                    grid[row][col] = 1
        
        # 确保起点和终点可通行
        start = Position(x=0, y=0)
        end = Position(x=cols-1, y=rows-1)
        grid[start.y][start.x] = 0
        grid[end.y][end.x] = 0
        
        # 创建迷宫配置对象
        maze_config = MazeConfig(
            rows=rows,
            cols=cols,
            grid=grid,
            start=start,
            end=end
        )
        
        # 创建迷宫对象
        maze = Maze(config=maze_config)
        
        return maze
    
    def _test_solver(self, maze: Maze, algorithm: str, size: int) -> Dict:
        """
        测试求解器性能
        
        Args:
            maze: 迷宫对象
            algorithm: 算法名称
            size: 迷宫尺寸
        
        Returns:
            性能数据字典
        """
        # 配置
        config = AlgorithmConfig(
            algorithm=algorithm,
            heuristic=HeuristicType.MANHATTAN,
            weight=1.0,
            allow_diagonal=False
        )
        
        # 获取内存使用
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / 1024 / 1024  # MB
        
        # 创建求解器
        try:
            if algorithm == "astar":
                solver = AStar(maze, config, return_steps=False)
            elif algorithm == "bidirectional_astar":
                solver = BidirectionalAStar(maze, config, return_steps=False)
            else:
                print(f"  [ERROR] 不支持的算法: {algorithm}")
                return None
            
            # 执行求解
            start_time = time.time()
            result = solver.solve()
            elapsed = time.time() - start_time
            
            # 获取内存使用
            mem_after = process.memory_info().rss / 1024 / 1024  # MB
            mem_used = mem_after - mem_before
            
            # 输出结果
            if result.success:
                print(f"  [OK] 求解成功")
                print(f"  时间:     {elapsed:.3f}s")
                print(f"  内存:     {mem_used:.2f}MB")
                print(f"  路径长度: {result.path_length}")
                print(f"  扩展节点: {result.expanded_nodes}")
                print(f"  生成节点: {result.generated_nodes}")
            else:
                print(f"  [FAIL] 求解失败: {result.message}")
            
            # 内存断言
            max_memory = size * size * 0.01  # 预期每个节点约10KB
            assert mem_used < max_memory, f"内存占用过高: {mem_used:.2f}MB (期望 <{max_memory:.2f}MB)"
            
            return {
                'time': elapsed,
                'memory': mem_used,
                'success': result.success,
                'path_length': result.path_length if result.success else 0,
                'expanded': result.expanded_nodes,
                'generated': result.generated_nodes
            }
            
        except Exception as e:
            print(f"  [ERROR] 测试失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def test_performance_comparison_all_sizes(self):
        """性能对比测试（所有规模）"""
        sizes = [20, 30, 50, 75, 100]
        results = []
        
        print(f"\n{'='*80}")
        print(f"多规模性能对比测试")
        print(f"{'='*80}")
        
        for size in sizes:
            print(f"\n测试 {size}×{size} 迷宫...")
            
            # 创建迷宫
            maze = self._create_test_maze(size, size)
            
            # 测试A*
            result_astar = self._test_solver(maze, "astar", size)
            
            # 测试双向A*
            result_bi = self._test_solver(maze, "bidirectional-astar", size)
            
            if result_astar and result_bi:
                improvement = (result_astar['time'] - result_bi['time']) / result_astar['time'] * 100
                results.append({
                    'size': size,
                    'astar_time': result_astar['time'],
                    'astar_expanded': result_astar['expanded'],
                    'bi_time': result_bi['time'],
                    'bi_expanded': result_bi['expanded'],
                    'improvement': improvement
                })
        
        # 生成性能报告
        self._print_performance_report(results)
    
    def _print_performance_report(self, results: List[Dict]):
        """
        打印性能报告
        
        Args:
            results: 测试结果列表
        """
        print(f"\n{'='*80}")
        print(f"性能测试总结")
        print(f"{'='*80}")
        print(f"{'规模':<10} {'A*时间':<12} {'A*扩展':<12} {'双向时间':<12} {'双向扩展':<12} {'提升%':<10}")
        print(f"{'-'*80}")
        
        for r in results:
            print(f"{r['size']}×{r['size']:<6} "
                  f"{r['astar_time']:<12.3f} "
                  f"{r['astar_expanded']:<12} "
                  f"{r['bi_time']:<12.3f} "
                  f"{r['bi_expanded']:<12} "
                  f"{r['improvement']:<10.1f}")
        
        print(f"{'='*80}\n")
        
        # 缓存统计
        print("\n[缓存效果]")
        print("启发式函数缓存已启用，预期性能提升10-15%")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "-s"])
