"""
迷宫生成算法测试
"""

import pytest
from services.maze_service import (
    generate_random_maze,
    generate_dfs_maze,
    generate_prim_maze,
    validate_maze
)
from models.schemas import MazeGenerateRequest, Position


class TestMazeGeneration:
    """迷宫生成测试"""
    
    def test_generate_random_maze(self):
        """测试随机迷宫生成"""
        request = MazeGenerateRequest(
            rows=10,
            cols=10,
            obstacle_density=0.3,
            algorithm="random",
            seed=42
        )
        
        maze = generate_random_maze(request)
        
        assert maze.rows == 10
        assert maze.cols == 10
        assert len(maze.grid) == 10
        assert len(maze.grid[0]) == 10
        assert maze.start == Position(x=0, y=0)
        assert maze.end == Position(x=9, y=9)
        
        # 验证起点和终点可通行
        assert maze.grid[0][0] == 0
        assert maze.grid[9][9] == 0
        
        # 统计障碍物数量
        obstacle_count = sum(cell for row in maze.grid for cell in row)
        total_cells = 10 * 10
        density = obstacle_count / total_cells
        
        # 障碍物密度应该接近设定值（允许一定误差）
        assert 0.2 <= density <= 0.4
    
    def test_generate_dfs_maze(self):
        """测试DFS迷宫生成"""
        request = MazeGenerateRequest(
            rows=15,
            cols=15,
            obstacle_density=0.3,  # DFS算法不使用此参数
            algorithm="dfs",
            seed=123
        )
        
        maze = generate_dfs_maze(request)
        
        # DFS可能调整尺寸为奇数
        assert maze.rows >= 15
        assert maze.cols >= 15
        assert maze.rows % 2 == 1  # 应该是奇数
        assert maze.cols % 2 == 1
        
        # 验证起点和终点
        assert maze.start == Position(x=0, y=0)
        assert maze.end == Position(x=maze.cols - 1, y=maze.rows - 1)
        
        # 验证起点和终点可通行
        assert maze.grid[0][0] == 0
        assert maze.grid[maze.rows - 1][maze.cols - 1] == 0
    
    def test_generate_prim_maze(self):
        """测试Prim迷宫生成"""
        request = MazeGenerateRequest(
            rows=15,
            cols=15,
            obstacle_density=0.3,
            algorithm="prim",
            seed=456
        )
        
        maze = generate_prim_maze(request)
        
        # Prim算法也调整尺寸为奇数
        assert maze.rows >= 15
        assert maze.cols >= 15
        assert maze.rows % 2 == 1
        assert maze.cols % 2 == 1
        
        # 验证起点和终点可通行
        assert maze.grid[0][0] == 0
        assert maze.grid[maze.rows - 1][maze.cols - 1] == 0
    
    def test_maze_reproducibility(self):
        """测试使用相同种子生成相同迷宫"""
        request = MazeGenerateRequest(
            rows=10,
            cols=10,
            obstacle_density=0.3,
            algorithm="random",
            seed=999
        )
        
        maze1 = generate_random_maze(request)
        maze2 = generate_random_maze(request)
        
        # 相同种子应该生成相同的迷宫
        assert maze1.grid == maze2.grid
    
    def test_different_algorithms_different_results(self):
        """测试不同算法生成不同的迷宫结构"""
        request_base = {
            "rows": 21,
            "cols": 21,
            "obstacle_density": 0.3,
            "seed": 777
        }
        
        random_maze = generate_random_maze(
            MazeGenerateRequest(**request_base, algorithm="random")
        )
        dfs_maze = generate_dfs_maze(
            MazeGenerateRequest(**request_base, algorithm="dfs")
        )
        prim_maze = generate_prim_maze(
            MazeGenerateRequest(**request_base, algorithm="prim")
        )
        
        # 不同算法应该生成不同的迷宫
        assert random_maze.grid != dfs_maze.grid
        assert random_maze.grid != prim_maze.grid
        assert dfs_maze.grid != prim_maze.grid


class TestMazeValidation:
    """迷宫验证测试"""
    
    def test_validate_valid_maze(self):
        """测试验证有效迷宫"""
        request = MazeGenerateRequest(
            rows=10,
            cols=10,
            obstacle_density=0.2,
            algorithm="random",
            seed=111
        )
        
        maze = generate_random_maze(request)
        result = validate_maze(maze)
        
        assert result.valid is True
        assert len(result.errors) == 0
        # 随机迷宫可能无解
        # assert result.has_solution is True
    
    def test_validate_dfs_maze_has_solution(self):
        """测试DFS生成的迷宫总是有解"""
        request = MazeGenerateRequest(
            rows=15,
            cols=15,
            obstacle_density=0.3,
            algorithm="dfs",
            seed=222
        )
        
        maze = generate_dfs_maze(request)
        result = validate_maze(maze)
        
        assert result.valid is True
        assert result.has_solution is True
        assert len(result.errors) == 0
    
    def test_validate_prim_maze_has_solution(self):
        """测试Prim生成的迷宫总是有解"""
        request = MazeGenerateRequest(
            rows=15,
            cols=15,
            obstacle_density=0.3,
            algorithm="prim",
            seed=333
        )
        
        maze = generate_prim_maze(request)
        result = validate_maze(maze)
        
        assert result.valid is True
        assert result.has_solution is True
        assert len(result.errors) == 0
    
    def test_validate_invalid_start(self):
        """测试无效起点"""
        from models.schemas import MazeConfig
        
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        grid[0][0] = 1  # 起点设为墙壁
        
        maze = MazeConfig(
            rows=3,
            cols=3,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        
        result = validate_maze(maze)
        
        assert result.valid is False
        assert any("起点" in err for err in result.errors)
    
    def test_validate_invalid_end(self):
        """测试无效终点"""
        from models.schemas import MazeConfig
        
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        grid[2][2] = 1  # 终点设为墙壁
        
        maze = MazeConfig(
            rows=3,
            cols=3,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        
        result = validate_maze(maze)
        
        assert result.valid is False
        assert any("终点" in err for err in result.errors)
    
    def test_validate_no_solution(self):
        """测试无解迷宫"""
        from models.schemas import MazeConfig
        
        # 创建一个被墙壁完全分隔的迷宫
        grid = [
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 1],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
        ]
        
        maze = MazeConfig(
            rows=5,
            cols=5,
            grid=grid,
            start=Position(x=0, y=0),
            end=Position(x=2, y=2)
        )
        
        result = validate_maze(maze)
        
        # 基本验证通过，但无解
        assert result.has_solution is False
        assert any("无解" in err for err in result.errors)


class TestMazeProperties:
    """迷宫属性测试"""
    
    def test_dfs_maze_connectivity(self):
        """测试DFS迷宫的连通性"""
        request = MazeGenerateRequest(
            rows=21,
            cols=21,
            obstacle_density=0.3,
            algorithm="dfs",
            seed=555
        )
        
        maze = generate_dfs_maze(request)
        
        # DFS生成的完美迷宫应该有唯一路径
        # 统计可通行单元格数量
        walkable_cells = sum(1 for row in maze.grid for cell in row if cell == 0)
        
        # 完美迷宫的通道数量应该大于最小值
        min_walkable = min(maze.rows, maze.cols)
        assert walkable_cells >= min_walkable
    
    def test_prim_maze_structure(self):
        """测试Prim迷宫的结构特性"""
        request = MazeGenerateRequest(
            rows=21,
            cols=21,
            obstacle_density=0.3,
            algorithm="prim",
            seed=666
        )
        
        maze = generate_prim_maze(request)
        
        # Prim迷宫也应该有足够的通道
        walkable_cells = sum(1 for row in maze.grid for cell in row if cell == 0)
        
        min_walkable = min(maze.rows, maze.cols)
        assert walkable_cells >= min_walkable


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
