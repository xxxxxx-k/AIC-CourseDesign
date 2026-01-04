"""
迷宫管理路由
提供迷宫生成、验证等接口
"""

from fastapi import APIRouter, HTTPException
from models.schemas import (
    MazeConfig,
    MazeGenerateRequest,
    MazeValidateResponse
)
from services.maze_service import (
    generate_random_maze,
    generate_dfs_maze,
    generate_prim_maze,
    validate_maze
)

router = APIRouter()


@router.post("/maze/generate", response_model=MazeConfig, summary="生成随机迷宫")
async def generate_maze(request: MazeGenerateRequest):
    """
    生成随机迷宫
    
    ## 参数说明
    
    - **rows**: 行数（1-200）
    - **cols**: 列数（1-200）
    - **obstacle_density**: 障碍物密度（0.0-0.8）
    - **algorithm**: 生成算法（random/dfs/prim）
    - **seed**: 随机种子（可选，用于重现）
    
    ## 算法对比
    
    - **random**: 随机障碍物分布，快速生成，适合测试
    - **dfs**: 深度优先搜索，生成长通道和较少分支的迷宫
    - **prim**: Prim最小生成树，生成更多分支和随机性的迷宫
    
    ## 请求示例
    
    ```json
    {
        "rows": 20,
        "cols": 20,
        "obstacle_density": 0.3,
        "algorithm": "dfs",
        "seed": 12345
    }
    ```
    
    ## 响应示例
    
    ```json
    {
        "rows": 20,
        "cols": 20,
        "grid": [[0, 1, 0, ...], ...],
        "start": {"x": 0, "y": 0},
        "end": {"x": 19, "y": 19}
    }
    ```
    
    ## 网格编码
    
    - `0`: 可通行
    - `1`: 障碍物
    """
    try:
        if request.algorithm == "dfs":
            maze = generate_dfs_maze(request)
        elif request.algorithm == "prim":
            maze = generate_prim_maze(request)
        else:
            maze = generate_random_maze(request)
        
        return maze
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成迷宫失败: {str(e)}")


@router.post("/maze/validate", response_model=MazeValidateResponse, summary="验证迷宫配置")
async def validate_maze_config(maze: MazeConfig):
    """
    验证迷宫配置的有效性
    
    ## 检查项
    
    - 尺寸是否合法
    - 起点终点是否在边界内
    - 起点终点是否可通行
    - 是否存在可行路径（使用BFS验证连通性）
    
    ## 请求示例
    
    ```json
    {
        "rows": 10,
        "cols": 10,
        "grid": [[0, 0, 0, ...], ...],
        "start": {"x": 0, "y": 0},
        "end": {"x": 9, "y": 9}
    }
    ```
    
    ## 响应示例
    
    **有效迷宫**：
    ```json
    {
        "is_valid": true,
        "message": "迷宫配置有效",
        "errors": []
    }
    ```
    
    **无效迷宫**：
    ```json
    {
        "is_valid": false,
        "message": "迷宫配置无效",
        "errors": [
            "起点不可通行",
            "不存在从起点到终点的路径"
        ]
    }
    ```
    """
    try:
        response = validate_maze(maze)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"验证失败: {str(e)}")
