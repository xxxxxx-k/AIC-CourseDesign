"""
A*算法迷宫求解系统 - 后端主程序
FastAPI应用入口
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import maze, algorithm, history

app = FastAPI(
    title="A*算法迷宫求解系统API",
    description="""
    ## 功能概述
    
    提供迷宫生成、路径求解、算法对比等功能的RESTful API
    
    ### 核心功能
    
    - **迷宫生成**：支持Random、DFS、Prim三种算法，自动验证连通性
    - **路径求解**：提供A*和双向A*算法，支持4种启发式函数
    - **实时推送**：WebSocket实时推送求解步骤和进度
    - **算法对比**：支持多种启发式函数性能对比
    
    ### 启发式函数
    
    - **Manhattan**：曼哈顿距离，适合四向移动
    - **Euclidean**：欧几里得距离，适合对角移动
    - **Chebyshev**：切比雪夫距离，适合八向移动
    - **Diagonal**：对角距离，兼顾四向和对角
    
    ### 迷宫生成算法
    
    - **Random**：随机障碍物，配置灵活
    - **DFS**：递归回溯，生成长走廊
    - **Prim**：最小生成树，分支更多
    
    ### 使用流程
    
    1. 生成迷宫：POST /api/maze/generate
    2. 求解路径：POST /api/solve（HTTP）或 WS /api/ws/solve（WebSocket）
    3. 查看历史：GET /api/history
    
    ### WebSocket协议
    
    **客户端消息**：
    ```json
    {
        "action": "start",
        "data": {
            "maze": {...},
            "algorithm": {...}
        }
    }
    ```
    
    **服务器消息**：
    - `type: "step"`：求解步骤
    - `type: "progress"`：进度更新
    - `type: "complete"`：求解完成
    - `type: "error"`：错误信息
    - `type: "ping"`：心跳检测
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "A*迷宫求解系统",
        "url": "https://github.com/yourusername/astar-maze"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# CORS配置 - 允许前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # 前端开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(maze.router, prefix="/api", tags=["迷宫管理"])
app.include_router(algorithm.router, prefix="/api", tags=["路径求解"])
app.include_router(history.router, prefix="/api", tags=["历史记录"])


@app.get("/")
async def root():
    """根路径 - API信息"""
    return {
        "message": "A*算法迷宫求解系统API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式自动重载
        log_level="info"
    )
