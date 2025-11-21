# ValueGuard API 测试指南

## 🚀 快速开始

### 1. 启动服务器
```bash
# 进入后端目录
cd backend

# 设置环境变量并启动服务器
DATABASE_URL="sqlite:///./valueguard.db" \
DEBUG=true \
SECRET_KEY="super-secure-256-bit-secret-key-valueguard-production-2024" \
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### 2. 运行测试脚本

#### 方式一：Python 测试脚本 (推荐)
```bash
# 运行所有测试
uv run python test_api.py

# 交互式测试
uv run python test_api.py --interactive

# 测试其他服务器
uv run python test_api.py http://localhost:8000
```

#### 方式二：Bash 测试脚本
```bash
# 直接运行
./api_test.sh
```

#### 方式三：手动 curl 测试
```bash
# 健康检查
curl http://localhost:8001/

# 详细健康检查
curl http://localhost:8001/health

# 查看API文档
open http://localhost:8001/docs
```

## 📊 当前可用的API接口

### 1. 健康检查接口
```http
GET /
GET /health
```

**响应示例**:
```json
{
  "message": "Welcome to ValueGuard Backend",
  "version": "0.1.0",
  "status": "healthy",
  "debug": true
}
```

### 2. 详细健康检查
```http
GET /health
```

**响应示例**:
```json
{
  "status": "healthy",
  "app_name": "ValueGuard Backend",
  "version": "0.1.0",
  "database_connected": "healthy",
  "debug_mode": true
}
```

### 3. API文档
```http
GET /docs     # Swagger UI
GET /redoc    # ReDoc
```

*注：仅在 DEBUG=true 时可用*

## 🧪 测试用例

### ✅ 当前测试覆盖
- [x] 根路径健康检查
- [x] 详细健康检查（含数据库状态）
- [x] API文档可访问性
- [x] CORS配置验证
- [x] 404错误处理
- [x] 无效端点处理

### ⏳ 后续需要开发的API
- [ ] 股票档案 CRUD (`/api/v1/stocks/`)
- [ ] 估值记录管理 (`/api/v1/valuations/`)
- [ ] 交易记录管理 (`/api/v1/trades/`)
- [ ] 检查清单管理 (`/api/v1/checklists/`)
- [ ] 用户认证 (`/api/v1/auth/`)

## 🔧 配置说明

### 必需的环境变量
```bash
SECRET_KEY="至少32个字符的安全密钥"
```

### 可选的环境变量
```bash
DATABASE_URL="数据库连接字符串"
DEBUG="true/false"
ALLOWED_ORIGINS="https://yourdomain.com,https://app.yourdomain.com"
```

### 安全配置
- **SECRET_KEY**: 必须设置，长度至少32字符
- **CORS**: 开发环境允许本地域名，生产环境需配置
- **调试模式**: 生产环境必须设置为 false

## 📋 测试结果解读

### 成功指标 ✅
- **状态码 200**: API正常响应
- **数据库状态 healthy**: 数据库连接正常
- **CORS头部存在**: 跨域配置正确
- **响应时间 < 100ms**: 性能良好

### 常见问题排查 ❌

#### 连接失败
```bash
❌ 无法连接到服务器
```
**解决方法**:
1. 检查服务器是否启动
2. 确认端口号是否正确
3. 检查防火墙设置

#### SECRET_KEY 错误
```bash
❌ SECRET_KEY 长度必须至少32个字符
```
**解决方法**:
```bash
export SECRET_KEY="your-32-character-or-longer-secret-key-here"
```

#### 数据库连接失败
```bash
❌ database_connected: "unhealthy"
```
**解决方法**:
1. 检查 DATABASE_URL 配置
2. 确认数据库服务是否运行
3. 检查数据库权限

## 🌐 浏览器访问

### API文档
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

### 直接测试
```bash
# 在浏览器中访问
http://localhost:8001/
http://localhost:8001/health
```

## 📚 开发工具

### 交互式测试模式
```bash
uv run python test_api.py --interactive
```

可用的交互命令：
- `1` - 健康检查
- `2` - 详细健康检查
- `3` - API文档
- `4` - CORS配置
- `5` - 服务器信息
- `6` - 无效端点
- `all` - 运行所有测试
- `quit` - 退出

---

## 🎯 下一步开发计划

1. **业务API开发**: 实现股票、估值、交易等核心功能
2. **用户认证**: JWT token认证机制
3. **输入验证**: 完善API输入验证和错误处理
4. **性能优化**: 添加缓存和查询优化
5. **监控告警**: 集成Prometheus和日志聚合

现在基础的API框架已经就绪，可以开始开发具体的业务逻辑了！