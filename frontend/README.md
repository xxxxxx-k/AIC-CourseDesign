# A*算法迷宫求解系统 - 前端

基于Vue 3 + TypeScript + Vite的现代化Web应用。

## 项目结构

```
frontend/
├── src/
│   ├── components/      # 组件
│   │   ├── Layout/     # 布局组件
│   │   ├── Maze/       # 迷宫组件
│   │   ├── Control/    # 控制组件
│   │   ├── Statistics/ # 统计组件
│   │   └── History/    # 历史组件
│   ├── stores/         # 状态管理
│   ├── visualizers/    # 可视化渲染
│   ├── utils/          # 工具函数
│   ├── types/          # TypeScript类型定义
│   ├── api/            # API接口
│   ├── assets/         # 静态资源
│   ├── App.vue         # 根组件
│   └── main.ts         # 入口文件
├── public/             # 公共资源
├── index.html          # HTML模板
├── package.json        # 依赖配置
├── vite.config.ts      # Vite配置
├── tsconfig.json       # TypeScript配置
└── README.md           # 说明文档
```

## 快速开始

### 1. 安装依赖

```bash
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问: http://localhost:3000

### 3. 构建生产版本

```bash
npm run build
```

### 4. 预览生产版本

```bash
npm run preview
```

## 技术栈

- **核心框架**: Vue 3（Composition API）
- **语言**: TypeScript
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **HTTP客户端**: Axios
- **图表库**: ECharts
- **代码规范**: ESLint + Prettier

## 主要功能

- 🎨 迷宫可视化绘制
- 🎬 算法动画演示
- 📊 性能对比分析
- 🎮 交互式控制
- 📝 历史记录管理
- 🌙 暗黑主题切换

## 开发规范

- 组件使用Composition API + `<script setup>`语法
- 使用TypeScript类型注解
- 遵循ESLint规则
- 使用Prettier格式化代码
