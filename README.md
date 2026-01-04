# A*算法迷宫求解系统

> 基于前后端分离架构的交互式A*算法可视化教学平台

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/vue-3.4-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.104-green.svg)](https://fastapi.tiangolo.com/)

## 📖 项目简介

本项目是一个完整的A*算法迷宫求解系统，采用现代化的前后端分离架构，提供直观的可视化界面和强大的功能扩展。系统不仅实现了经典A*算法，还支持多种算法变体、启发式函数对比、动态演示等高级功能。

### 核心特性

- 🎯 **多种算法支持**: A*、双向A*、加权A*、Theta*、JPS
- 🧭 **多种启发式函数**: 曼哈顿、欧几里得、切比雪夫、对角线距离
- 🎬 **动态可视化**: 逐步演示搜索过程，支持播放控制
- 📊 **性能对比**: 并行运行多种算法，生成对比图表
- 🎨 **手绘迷宫**: 支持手动绘制、随机生成、导入导出
- 📈 **数据统计**: 实时展示扩展节点数、执行时间等指标
- 💾 **历史记录**: 保存搜索历史，支持回放分析
- 🌐 **Web界面**: 响应式设计，跨平台访问

## 🏗️ 技术架构

### 后端技术栈
- **Web框架**: FastAPI 0.104+
- **语言**: Python 3.10
- **ASGI服务器**: Uvicorn
- **数据验证**: Pydantic
- **WebSocket**: FastAPI内置支持

### 前端技术栈
- **框架**: Vue 3 (Composition API)
- **语言**: TypeScript
- **UI组件**: Element Plus
- **状态管理**: Pinia
- **构建工具**: Vite
- **数据可视化**: ECharts
- **HTTP客户端**: Axios

## 📂 项目结构

```
AIC-CourseDesign/
├── backend/                    # 后端服务
│   ├── algorithms/            # 算法实现
│   │   ├── core/             # 核心数据结构
│   │   ├── astar/            # A*算法及变体
│   │   ├── heuristics/       # 启发式函数
│   │   └── jps/              # JPS算法
│   ├── routers/              # API路由
│   ├── services/             # 业务逻辑层
│   ├── models/               # 数据模型
│   ├── tests/                # 测试用例
│   ├── main.py               # 应用入口
│   ├── requirements.txt      # Python依赖
│   └── README.md
│
├── frontend/                  # 前端应用
│   ├── src/
│   │   ├── components/       # Vue组件
│   │   │   ├── Layout/      # 布局组件
│   │   │   ├── Maze/        # 迷宫组件
│   │   │   ├── Control/     # 控制面板
│   │   │   └── Statistics/  # 统计图表
│   │   ├── stores/          # Pinia状态管理
│   │   ├── api/             # API接口封装
│   │   ├── types/           # TypeScript类型
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面视图
│   │   ├── App.vue
│   │   └── main.ts
│   ├── package.json
│   ├── vite.config.ts
│   └── README.md
│
├── A-需求分析.md              # 需求文档
├── B-总体设计方案.md          # 设计文档
├── C-开发里程碑与任务清单.md  # 开发计划
└── README.md                  # 本文件
```

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 16+
- Conda (推荐)

### 后端启动

```bash
# 1. 创建并激活虚拟环境
conda create -n astar-maze python=3.10 -y
conda activate astar-maze

# 2. 安装依赖
cd backend
pip install -r requirements.txt

# 3. 启动服务
python main.py
```

后端服务将在 http://localhost:8000 启动
- API文档: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 前端启动

```bash
# 1. 安装依赖
cd frontend
npm install

# 2. 启动开发服务器
npm run dev
```

前端应用将在 http://localhost:3000 启动

### 访问系统

打开浏览器访问 http://localhost:3000 即可使用完整功能。

## 📚 文档

- [需求分析文档](A-需求分析.md) - 详细的功能需求和用户故事
- [总体设计方案](B-总体设计方案.md) - 系统架构和技术设计
- [开发里程碑](C-开发里程碑与任务清单.md) - 开发计划和任务分解
- [后端API文档](http://localhost:8000/docs) - 自动生成的Swagger文档

## 🎯 功能演示

### 1. 迷宫生成
支持三种生成方式：
- 随机生成（可调节障碍物密度）
- DFS算法生成
- Prim算法生成

### 2. 路径求解
选择算法和启发式函数，一键求解：
```
算法: A* / 双向A* / 加权A* / Theta* / JPS
启发函数: 曼哈顿 / 欧几里得 / 切比雪夫 / 对角线
```

### 3. 动态演示
- 逐步播放搜索过程
- 高亮开放列表/封闭列表
- 显示节点f/g/h值
- 可调节播放速度

### 4. 性能对比
同时运行多种算法，生成对比报告：
- 路径长度对比
- 扩展节点数对比
- 执行时间对比
- 可视化图表展示

## 🛠️ 开发指南

### 后端开发

```bash
# 运行测试
pytest

# 代码格式化
black .

# 代码检查
flake8
```

### 前端开发

```bash
# 构建生产版本
npm run build

# 预览构建结果
npm run preview

# 代码检查
npm run lint
```

### API接口示例

```python
# 生成迷宫
POST /api/maze/generate
{
  "rows": 30,
  "cols": 20,
  "obstacle_density": 0.3
}

# 求解路径
POST /api/solve
{
  "maze": {...},
  "algorithm": {
    "algorithm": "astar",
    "heuristic": "manhattan"
  },
  "return_steps": true
}
```

## 📊 性能指标

在标准配置下（Intel i5, 8GB RAM）：

| 迷宫规模 | 算法 | 平均时间 | 内存占用 |
|---------|------|----------|----------|
| 30×20 | A* | < 50ms | < 10MB |
| 50×50 | A* | < 200ms | < 20MB |
| 100×100 | A* | < 1s | < 50MB |

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/)：

- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具变动

## 📝 License

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 👥 作者

**课程设计项目组**

- 指导教师: [教师姓名]
- 开发成员: [成员列表]

## 🙏 致谢

感谢以下开源项目：

- [FastAPI](https://fastapi.tiangolo.com/)
- [Vue.js](https://vuejs.org/)
- [Element Plus](https://element-plus.org/)
- [ECharts](https://echarts.apache.org/)

## 📮 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 [Issue](https://github.com/your-repo/issues)
- 发送邮件至: your-email@example.com

---

**最后更新**: 2025-12-30  
**版本**: v1.0.0 (框架版)
