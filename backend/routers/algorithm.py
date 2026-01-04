"""
算法求解路由
提供路径求解、算法对比等接口
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import List
import uuid
from models.schemas import (
    SolveRequest,
    SearchResult,
    CompareRequest,
    ComparisonResult
)
from services.solver_service import solve_maze, compare_algorithms
from services.websocket_manager import manager
from services.realtime_solver import solve_with_realtime_updates
import json

router = APIRouter()


@router.post("/solve", response_model=SearchResult, summary="求解迷宫路径")
async def solve(request: SolveRequest):
    """
    使用指定算法求解迷宫路径
    
    ## 参数说明
    
    - **maze**: 迷宫配置（rows, cols, grid, start, end）
    - **algorithm**: 算法配置
      - `algorithm`: 算法类型（astar/bidirectional_astar）
      - `heuristic`: 启发式函数（manhattan/euclidean/chebyshev/diagonal）
      - `weight`: 启发式权重（0.1-10.0，默认1.0）
      - `allow_diagonal`: 是否允许对角移动（默认false）
    - **return_steps**: 是否返回详细步骤，用于可视化（默认false）
    
    ## 算法选择建议
    
    - **小迷宫(≤20x20)**: 使用 `astar`，速度快
    - **大迷宫(>20x20)**: 使用 `bidirectional_astar`，可提升58%性能
    
    ## 启发式函数对比
    
    - **manhattan**: 四向移动最优，计算最快
    - **euclidean**: 适合对角移动，更准确
    - **chebyshev**: 八向移动最优
    - **diagonal**: 兼顾四向和对角
    
    ## 请求示例
    
    ```json
    {
        "maze": {
            "rows": 10,
            "cols": 10,
            "grid": [[0, 0, ...], ...],
            "start": {"x": 0, "y": 0},
            "end": {"x": 9, "y": 9}
        },
        "algorithm": {
            "algorithm": "astar",
            "heuristic": "manhattan",
            "weight": 1.0,
            "allow_diagonal": false
        },
        "return_steps": true
    }
    ```
    
    ## 响应示例
    
    ```json
    {
        "success": true,
        "path": [
            {"x": 0, "y": 0},
            {"x": 1, "y": 0},
            ...
            {"x": 9, "y": 9}
        ],
        "path_length": 18,
        "expanded_nodes": 99,
        "generated_nodes": 108,
        "execution_time": 0.0021,
        "steps": [
            {
                "current": {"x": 0, "y": 0},
                "neighbors": [...],
                "open_list": [...],
                "closed_list": [...]
            },
            ...
        ],
        "message": "成功找到路径"
    }
    ```
    
    ## 性能指标说明
    
    - **path_length**: 路径长度（节点数）
    - **expanded_nodes**: 从open列表中取出的节点数
    - **generated_nodes**: 生成的总节点数
    - **execution_time**: 算法执行时间（秒）
    """
    try:
        result = solve_maze(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"求解失败: {str(e)}")


@router.post("/solve/compare", response_model=List[ComparisonResult], summary="对比多种算法")
async def compare(request: CompareRequest):
    """
    对比多种算法的性能
    
    ## 用途
    
    用于评估不同算法和启发式函数在同一迷宫上的性能差异
    
    ## 请求示例
    
    ```json
    {
        "maze": {
            "rows": 20,
            "cols": 20,
            "grid": [[0, 0, ...], ...],
            "start": {"x": 0, "y": 0},
            "end": {"x": 19, "y": 19}
        },
        "algorithms": [
            {
                "algorithm": "astar",
                "heuristic": "manhattan",
                "weight": 1.0,
                "allow_diagonal": false
            },
            {
                "algorithm": "astar",
                "heuristic": "euclidean",
                "weight": 1.0,
                "allow_diagonal": false
            },
            {
                "algorithm": "bidirectional_astar",
                "heuristic": "manhattan",
                "weight": 1.0,
                "allow_diagonal": false
            }
        ]
    }
    ```
    
    ## 响应示例
    
    ```json
    [
        {
            "algorithm_name": "A* (Manhattan)",
            "success": true,
            "path_length": 38,
            "expanded_nodes": 201,
            "generated_nodes": 245,
            "execution_time": 0.0045
        },
        {
            "algorithm_name": "A* (Euclidean)",
            "success": true,
            "path_length": 38,
            "expanded_nodes": 195,
            "generated_nodes": 238,
            "execution_time": 0.0042
        },
        {
            "algorithm_name": "Bidirectional A* (Manhattan)",
            "success": true,
            "path_length": 38,
            "expanded_nodes": 84,
            "generated_nodes": 102,
            "execution_time": 0.0019
        }
    ]
    ```
    
    ## 分析建议
    
    - 比较 **expanded_nodes**：节点数越少，算法效率越高
    - 比较 **execution_time**：执行时间越短，性能越好
    - **path_length** 相同说明都找到了最优路径
    """
    try:
        results = compare_algorithms(request)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对比失败: {str(e)}")


@router.websocket("/ws/solve")
async def websocket_solve(websocket: WebSocket):
    """
    WebSocket实时求解
    
    协议说明：
    
    客户端发送：
    {
        "action": "start",
        "data": {
            "maze": MazeConfig,
            "algorithm": AlgorithmConfig,
            "return_steps": true
        }
    }
    
    或心跳响应：
    {
        "action": "pong"
    }
    
    服务器推送：
    1. 步骤消息：
    {
        "type": "step",
        "data": SearchStep,
        "timestamp": "ISO时间戳"
    }
    
    2. 进度消息：
    {
        "type": "progress",
        "progress": 0-100,
        "message": "进度描述",
        "timestamp": "ISO时间戳"
    }
    
    3. 完成消息：
    {
        "type": "complete",
        "data": SearchResult,
        "timestamp": "ISO时间戳"
    }
    
    4. 错误消息：
    {
        "type": "error",
        "message": "错误描述",
        "timestamp": "ISO时间戳"
    }
    
    5. 心跳包：
    {
        "type": "ping",
        "timestamp": "ISO时间戳"
    }
    """
    # 生成客户端ID
    client_id = str(uuid.uuid4())
    
    try:
        # 建立连接
        await manager.connect(websocket, client_id)
        
        # 发送欢迎消息
        await manager.send_personal_message({
            "type": "connected",
            "client_id": client_id,
            "message": "WebSocket连接成功"
        }, client_id)
        
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message = json.loads(data)
            
            action = message.get("action")
            
            if action == "start":
                # 解析求解请求
                request_data = message.get("data")
                if not request_data:
                    await manager.send_error("缺少请求数据", client_id)
                    continue
                
                try:
                    request = SolveRequest(**request_data)
                    
                    # 定义步骤回调
                    async def step_callback(step):
                        await manager.send_step(step.model_dump(), client_id)
                    
                    # 定义进度回调
                    async def progress_callback(progress, msg):
                        await manager.send_progress(progress, msg, client_id)
                    
                    # 执行实时求解
                    result = await solve_with_realtime_updates(
                        request,
                        step_callback if request.return_steps else None,
                        progress_callback
                    )
                    
                    # 发送完成消息
                    await manager.send_complete(result.model_dump(), client_id)
                
                except Exception as e:
                    await manager.send_error(f"求解失败: {str(e)}", client_id)
            
            elif action == "pong":
                # 心跳响应，不做处理
                pass
            
            elif action == "stop":
                # 客户端请求停止
                await manager.send_personal_message({
                    "type": "stopped",
                    "message": "已停止求解"
                }, client_id)
            
            else:
                await manager.send_error(f"未知操作: {action}", client_id)
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        print(f"[WebSocket] 客户端 {client_id} 主动断开连接")
    
    except Exception as e:
        print(f"[WebSocket] 异常: {e}")
        try:
            await manager.send_error(str(e), client_id)
        except:
            pass
        manager.disconnect(client_id)


@router.get("/ws/status", summary="获取WebSocket状态")
async def websocket_status():
    """
    获取WebSocket连接状态
    
    返回：
    - 当前连接数
    - 活动连接列表
    """
    return {
        "connection_count": manager.get_connection_count(),
        "connections": [
            manager.get_connection_info(client_id)
            for client_id in manager.active_connections.keys()
        ]
    }
