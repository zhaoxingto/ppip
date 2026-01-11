# Frontend (Vue 3 + Vite + Naive UI)

## 启动步骤
```bash
cd frontend
npm install
npm run dev -- --open
```
默认联调地址 `http://127.0.0.1:5173`，接口基地址配置在 `.env.development`。

## 目录结构
```
frontend/
  src/
    components/        # 通用组件
    pages/             # 视图页面（登录、仪表盘、注册公司）
    router/            # Vue Router 配置
    stores/            # Pinia 状态
    services/          # Axios 实例与 API 封装
    plugins/           # Naive UI 等插件注册
    styles/            # 全局样式
```

## 常用命令
- `npm run dev`：开发模式
- `npm run build`：打包构建
- `npm run preview`：构建结果预览
