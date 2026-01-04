"""
迷宫生成服务
提供随机迷宫生成、验证等功能
"""

import random
from typing import List, Tuple, Optional
from models.schemas import MazeConfig, Position, MazeGenerateRequest, MazeValidateResponse
from algorithms.core import Maze
from algorithms.astar import AStar
from models.schemas import AlgorithmConfig, AlgorithmType, HeuristicType


def generate_random_maze(request: MazeGenerateRequest) -> MazeConfig:
    """
    生成随机迷宫
    
    Args:
        request: 生成请求
        
    Returns:
        迷宫配置
    """
    if request.seed is not None:
        random.seed(request.seed)
    
    rows, cols = request.rows, request.cols
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    
    # 随机生成障碍物
    obstacle_count = int(rows * cols * request.obstacle_density)
    positions = [(i, j) for i in range(rows) for j in range(cols)]
    
    # 设置起点和终点
    start = Position(x=0, y=0)
    end = Position(x=cols - 1, y=rows - 1)
    
    # 移除起点和终点位置
    positions.remove((start.y, start.x))
    positions.remove((end.y, end.x))
    
    # 随机选择障碍物位置
    obstacle_positions = random.sample(positions, min(obstacle_count, len(positions)))
    
    for y, x in obstacle_positions:
        grid[y][x] = 1
    
    return MazeConfig(
        rows=rows,
        cols=cols,
        grid=grid,
        start=start,
        end=end
    )


def generate_dfs_maze(request: MazeGenerateRequest) -> MazeConfig:
    """
    使用深度优先搜索生成迷宫（递归回溯算法）
    生成的迷宫具有长通道和较少的分支
    
    Args:
        request: 生成请求
        
    Returns:
        迷宫配置
    """
    if request.seed is not None:
        random.seed(request.seed)
    
    rows, cols = request.rows, request.cols
    
    # 确保尺寸为奇数，便于生成完美迷宫
    if rows % 2 == 0:
        rows += 1
    if cols % 2 == 0:
        cols += 1
    
    # 初始化全为墙壁
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    
    def carve_passages(x: int, y: int):
        """DFS雕刻通道"""
        grid[y][x] = 0
        
        # 四个方向：上下左右，每次移动2格
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            
            # 检查新位置是否在边界内且未访问
            if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] == 1:
                # 打通当前位置和新位置之间的墙壁
                grid[y + dy // 2][x + dx // 2] = 0
                # 递归访问新位置
                carve_passages(nx, ny)
    
    # 从(1,1)开始生成（第一个单元格位置）
    start_x = 1
    start_y = 1
    carve_passages(start_x, start_y)
    
    # 确保起点(0,0)和终点可通行
    grid[0][0] = 0
    grid[0][1] = 0  # 连接到生成的迷宫
    grid[rows - 1][cols - 1] = 0
    grid[rows - 2][cols - 1] = 0  # 连接到生成的迷宫
    
    return MazeConfig(
        rows=rows,
        cols=cols,
        grid=grid,
        start=Position(x=0, y=0),
        end=Position(x=cols - 1, y=rows - 1)
    )


def generate_prim_maze(request: MazeGenerateRequest) -> MazeConfig:
    """
    使用Prim最小生成树算法生成迷宫
    生成的迷宫具有更多的短路径和分支，相比DFS更加随机
    
    Args:
        request: 生成请求
        
    Returns:
        迷宫配置
    """
    if request.seed is not None:
        random.seed(request.seed)
    
    rows, cols = request.rows, request.cols
    
    # 确保尺寸为奇数
    if rows % 2 == 0:
        rows += 1
    if cols % 2 == 0:
        cols += 1
    
    # 初始化全为墙壁
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    
    # 从随机位置开始
    start_x = random.randrange(1, cols, 2)
    start_y = random.randrange(1, rows, 2)
    grid[start_y][start_x] = 0
    
    # 墙壁列表（包含相邻的墙壁）
    walls = []
    
    def add_walls(x: int, y: int):
        """添加单元格周围的墙壁到列表"""
        # 上下左右四个方向的墙壁
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            wx, wy = x + dx, y + dy
            if 0 <= wx < cols and 0 <= wy < rows and grid[wy][wx] == 1:
                # 检查这个墙壁是否已经在列表中
                if (wx, wy) not in walls:
                    walls.append((wx, wy))
    
    # 添加起始单元格周围的墙壁
    add_walls(start_x, start_y)
    
    while walls:
        # 随机选择一个墙壁
        wall_x, wall_y = walls.pop(random.randint(0, len(walls) - 1))
        
        # 找到墙壁分隔的两个单元格
        cells = []
        
        # 检查墙壁是水平还是垂直的
        # 垂直墙壁（x是奇数）
        if wall_x % 2 == 1:
            if wall_y > 0 and grid[wall_y - 1][wall_x] == 0:
                cells.append((wall_x, wall_y - 1))
            if wall_y < rows - 1 and grid[wall_y + 1][wall_x] == 0:
                cells.append((wall_x, wall_y + 1))
        # 水平墙壁（y是奇数）
        else:
            if wall_x > 0 and grid[wall_y][wall_x - 1] == 0:
                cells.append((wall_x - 1, wall_y))
            if wall_x < cols - 1 and grid[wall_y][wall_x + 1] == 0:
                cells.append((wall_x + 1, wall_y))
        
        # 如果墙壁恰好分隔一个已访问和一个未访问的单元格
        if len(cells) == 1:
            # 打通这堵墙
            grid[wall_y][wall_x] = 0
            
            # 找到未访问的单元格（墙壁另一侧）
            cell_x, cell_y = cells[0]
            
            # 根据墙壁方向找到对面的单元格
            if wall_x % 2 == 1:  # 垂直墙壁
                opposite_y = wall_y + (wall_y - cell_y)
                if 0 <= opposite_y < rows:
                    grid[opposite_y][wall_x] = 0
                    add_walls(wall_x, opposite_y)
            else:  # 水平墙壁
                opposite_x = wall_x + (wall_x - cell_x)
                if 0 <= opposite_x < cols:
                    grid[wall_y][opposite_x] = 0
                    add_walls(opposite_x, wall_y)
    
    # 确保起点和终点可通行
    grid[0][0] = 0
    grid[0][1] = 0
    grid[1][0] = 0
    grid[rows - 1][cols - 1] = 0
    grid[rows - 2][cols - 1] = 0
    grid[rows - 1][cols - 2] = 0
    
    return MazeConfig(
        rows=rows,
        cols=cols,
        grid=grid,
        start=Position(x=0, y=0),
        end=Position(x=cols - 1, y=rows - 1)
    )


def validate_maze(maze_config: MazeConfig) -> MazeValidateResponse:
    """
    验证迷宫配置（增强版）
    
    验证项：
    1. 基本格式验证（尺寸、网格）
    2. 起点终点有效性
    3. 连通性检查（使用BFS）
    4. 可解性检查（使用A*）
    
    Args:
        maze_config: 迷宫配置
        
    Returns:
        验证响应
    """
    errors = []
    warnings = []
    
    # 验证尺寸
    if maze_config.rows <= 0 or maze_config.cols <= 0:
        errors.append("迷宫尺寸必须大于0")
        return MazeValidateResponse(valid=False, errors=errors, has_solution=False)
    
    if maze_config.rows > 200 or maze_config.cols > 200:
        warnings.append(f"迷宫尺寸({maze_config.rows}x{maze_config.cols})较大，可能影响性能")
    
    # 验证网格
    if len(maze_config.grid) != maze_config.rows:
        errors.append(f"网格行数({len(maze_config.grid)})与配置不符({maze_config.rows})")
    
    for i, row in enumerate(maze_config.grid):
        if len(row) != maze_config.cols:
            errors.append(f"第{i}行列数({len(row)})与配置不符({maze_config.cols})")
        for j, cell in enumerate(row):
            if cell not in [0, 1]:
                errors.append(f"单元格({j},{i})值无效: {cell}，必须为0或1")
    
    if errors:
        return MazeValidateResponse(valid=False, errors=errors, has_solution=False)
    
    # 验证起点
    if not (0 <= maze_config.start.x < maze_config.cols and 
            0 <= maze_config.start.y < maze_config.rows):
        errors.append(f"起点坐标越界: ({maze_config.start.x}, {maze_config.start.y})")
    elif maze_config.grid[maze_config.start.y][maze_config.start.x] == 1:
        errors.append("起点位置不可通行")
    
    # 验证终点
    if not (0 <= maze_config.end.x < maze_config.cols and 
            0 <= maze_config.end.y < maze_config.rows):
        errors.append(f"终点坐标越界: ({maze_config.end.x}, {maze_config.end.y})")
    elif maze_config.grid[maze_config.end.y][maze_config.end.x] == 1:
        errors.append("终点位置不可通行")
    
    if errors:
        return MazeValidateResponse(valid=False, errors=errors, has_solution=False)
    
    # 统计信息
    total_cells = maze_config.rows * maze_config.cols
    obstacle_count = sum(cell for row in maze_config.grid for cell in row)
    walkable_count = total_cells - obstacle_count
    density = obstacle_count / total_cells if total_cells > 0 else 0
    
    if density > 0.8:
        warnings.append(f"障碍物密度过高({density:.1%})，可能导致无解")
    
    if walkable_count < 2:
        errors.append("可通行单元格数量不足")
        return MazeValidateResponse(valid=False, errors=errors, has_solution=False)
    
    # 连通性快速检查（BFS）
    has_solution = _check_connectivity_bfs(maze_config)
    
    if not has_solution:
        errors.append("迷宫无解：起点与终点之间不存在可通行路径")
        return MazeValidateResponse(valid=False, errors=errors, has_solution=False)
    
    # 使用A*验证路径（可选，已经用BFS确认连通性）
    try:
        maze = Maze(maze_config)
        solver = AStar(
            maze,
            AlgorithmConfig(
                algorithm=AlgorithmType.ASTAR,
                heuristic=HeuristicType.MANHATTAN
            ),
            return_steps=False
        )
        result = solver.solve()
        
        if not result.success:
            errors.append("A*算法未找到路径（内部错误）")
            has_solution = False
    except Exception as e:
        warnings.append(f"A*验证失败: {str(e)}")
    
    valid = len(errors) == 0
    
    return MazeValidateResponse(
        valid=valid,
        errors=errors if errors else [],
        has_solution=has_solution
    )


def _check_connectivity_bfs(maze_config: MazeConfig) -> bool:
    """
    使用BFS快速检查起点到终点的连通性
    
    Args:
        maze_config: 迷宫配置
        
    Returns:
        是否连通
    """
    from collections import deque
    
    start = maze_config.start
    end = maze_config.end
    grid = maze_config.grid
    rows = maze_config.rows
    cols = maze_config.cols
    
    # BFS队列
    queue = deque([start])
    visited = {(start.x, start.y)}
    
    # 四个方向
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    
    while queue:
        current = queue.popleft()
        
        # 到达终点
        if current.x == end.x and current.y == end.y:
            return True
        
        # 扩展邻居
        for dx, dy in directions:
            nx = current.x + dx
            ny = current.y + dy
            
            # 检查边界和可通行性
            if (0 <= nx < cols and 0 <= ny < rows and
                grid[ny][nx] == 0 and (nx, ny) not in visited):
                visited.add((nx, ny))
                queue.append(Position(x=nx, y=ny))
    
    return False
