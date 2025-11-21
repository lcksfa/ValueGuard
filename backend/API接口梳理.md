# ValueGuard Backend API 接口梳理

## 📋 当前API概览

### 🔍 健康检查接口

#### 1. 根路径健康检查
- **URL**: `GET /`
- **描述**: 简单的健康检查端点
- **响应**:
  ```json
  {
    "message": "Welcome to ValueGuard Backend",
    "version": "0.1.0",
    "status": "healthy",
    "debug": true
  }
  ```

#### 2. 详细健康检查
- **URL**: `GET /health`
- **描述**: 详细的健康检查，包含数据库连接状态
- **响应**:
  ```json
  {
    "status": "healthy",
    "app_name": "ValueGuard Backend",
    "version": "0.1.0",
    "database_connected": "healthy",
    "debug_mode": true
  }
  ```

### 📚 API 文档

- **Swagger UI**: `GET /docs` (仅开发环境)
- **ReDoc**: `GET /redoc` (仅开发环境)

---

## 🔧 技术配置

### 服务器信息
- **地址**: http://localhost:8001
- **框架**: FastAPI
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **安全要求**:
  - SECRET_KEY 必须设置 (至少32字符)
  - CORS 已配置安全限制

### 中间件配置
- **CORS**:
  - 开发环境: 允许 `localhost:3000`, `localhost:5173`
  - 生产环境: 通过 `ALLOWED_ORIGINS` 环境变量配置
  - 允许方法: GET, POST, PUT, DELETE, OPTIONS
  - 允许头部: Content-Type, Authorization, Accept

---

## 📊 数据模型概览

### 已定义的核心模型
1. **StockProfile** - 股票档案
2. **TradeJournal** - 交易记录
3. **ValuationLog** - 估值记录
4. **ChecklistTemplate** - 检查清单模板

### 模型关系
- StockProfile (1) → (N) TradeJournal
- StockProfile (1) → (N) ValuationLog
- ChecklistTemplate 独立存在

---

## ⚠️ 当前状态

### ✅ 已完成
- 数据库模型定义和表创建
- 健康检查API
- 安全配置 (CORS, SECRET_KEY验证)
- 结构化日志系统
- 异步数据库支持

### 🔄 待开发
- 业务逻辑API (股票档案CRUD)
- 估值计算API
- 交易记录API
- 检查清单API
- 用户认证和授权
- API输入验证和错误处理

---

## 🧪 测试环境

### 开发服务器
```bash
# 启动服务器 (端口8001)
DATABASE_URL="sqlite:///./valueguard.db" \
DEBUG=true \
SECRET_KEY="super-secure-256-bit-secret-key-valueguard-production-2024" \
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### 环境变量
- `DATABASE_URL`: 数据库连接字符串
- `DEBUG`: 调试模式开关
- `SECRET_KEY`: 应用密钥 (必需，至少32字符)

---

## 📖 API 使用说明

### 安全注意事项
1. **SECRET_KEY**: 生产环境必须设置强密钥
2. **CORS**: 生产环境需要配置允许的域名
3. **数据库连接**: 确保连接字符串的安全性

### 错误处理
- 结构化错误响应
- 详细的错误日志记录
- 生产环境隐藏敏感信息

### 扩展性
- 模块化设计便于添加新API
- 支持环境配置
- 异步支持高并发