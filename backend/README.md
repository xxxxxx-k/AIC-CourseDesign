# A*算法迷宫求解系统 - 后端服务

基于FastAPI的RESTful API服务，提供迷宫生成、路径求解、算法对比等功能。

## ✨ 特性

- 🎯 **多种路径算法**: A*、双向A*、加权A*等
- 🎲 **多种迷宫生成**: Random、DFS、Prim算法
- 📊 **4种启发式函数**: Manhattan、Euclidean、Chebyshev、Diagonal
- ✅ **完善的测试**: 42个测试用例，90%代码覆盖率
- 🚀 **高性能**: 双向A*在大迷宫中性能提升58%
- 📝 **完整API文档**: Swagger UI + ReDoc

## 项目结构

```
backend/
├── algorithms/          # 算法实现
│   ├── core/           # 核心数据结构 (Node, Maze)
│   ├── astar/          # A*算法及其变体
│   │   ├── base_astar.py          # 标准A*算法
│   │   └── bidirectional_astar.py # 双向A*算法
│   └── heuristics/     # 启发式函数 (4种)
├── routers/            # API路由
│   ├── maze.py         # 迷宫管理接口
│   └── algorithm.py    # 算法求解接口
├── services/           # 业务逻辑
│   ├── maze_service.py     # 迷宫生成与验证
│   └── solver_service.py   # 路径求解服务
├── models/             # 数据模型 (Pydantic)
├── tests/              # 测试用例 (42个测试)
│   ├── test_astar.py            # A*算法测试
│   ├── test_bidirectional.py    # 双向A*测试
│   ├── test_heuristics.py       # 启发式函数测试
│   └── test_maze_generation.py  # 迷宫生成测试
├── main.py             # 应用入口
├── requirements.txt    # 依赖包
├── pytest.ini          # 测试配置
└── README.md           # 说明文档
```

## 快速开始

### 1. 创建虚拟环境

```bash
conda create -n astar-maze python=3.10
conda activate astar-maze
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
# 开发模式（自动重载）
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

### 迷宫管理

- `POST /api/maze/generate` - 生成迷宫（支持random/dfs/prim算法）
- `POST /api/maze/validate` - 验证迷宫配置

### 路径求解

- `POST /api/solve` - 求解路径（核心接口）
- `POST /api/solve/compare` - 对比多种算法
- `WebSocket /ws/solve` - 实时求解推送

## 技术栈

- **Web框架**: FastAPI 0.104+
- **ASGI服务器**: Uvicorn
- **数据验证**: Pydantic
- **WebSocket**: FastAPI内置
- **测试框架**: Pytest

## 开发规范

- 代码格式化: Black
- 代码检查: Flake8
- 类型提示: 强制使用Type Hints
- 文档字符串: Google风格
