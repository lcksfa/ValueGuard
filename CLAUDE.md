# ValueGuard Project Guidelines

## 1. 项目概述
ValueGuard 是一个基于价值投资理念（格雷厄姆/巴菲特）的个人投资管理系统，专注于 A 股市场。
核心理念：重决策质量，轻交易频率；重安全边际，轻短期波动。

## 2. 技术架构 (Monorepo)
- **根目录**: `ValueGuard/`
- **后端 (`/backend`)**:
  - 语言: Python 3.10+
  - 包管理: **uv** (必须使用 uv add/run, 禁止使用 pip)
  - 框架: FastAPI (Async), SQLModel (ORM), Celery (Tasks)
  - AI/Agent: LangGraph, OpenAI API
  - 数据库: PostgreSQL + pgvector
- **前端 (`/frontend`)**:
  - 语言: TypeScript, React 18
  - 构建: Vite
  - UI库: Shadcn/ui, Tailwind CSS
  - 图表: Apache ECharts
  - 状态: Zustand, TanStack Query

## 3. 编码规范 (Code Conventions)

### 通用
- **语言**: 代码注释和文档使用中文（简体）。
- **错误处理**: 显式处理错误，不要吞掉 Exception。
- **依赖管理**: 使用 uv 管理依赖，禁止使用 pip。
- **数据库**: 使用 PostgreSQL，不使用 SQLite。
- **AI/Agent**: 使用 Langchain，不使用其他框架。
- **每个文档只包含一个主题**： 避免多个主题混在一起，导致难以理解和维护。别担心文档数量太大。

### Python (Backend)
- **类型提示**: 必须使用 Python Type Hints。
- **ORM**: 使用 `SQLModel` 定义表结构。
- **API**: 使用 Pydantic 模型进行输入/输出验证。
- **A股数据**:
  - 涉及股票代码时，A股代码需标准化（如 `600519.SH`, `000001.SZ`）。
  - 数据源优先使用 Tushare，备用 AkShare。
- **异步**: 数据库操作和外部 API 调用必须使用 `async/await`。

### TypeScript (Frontend)
- **类型安全**: 禁止使用 `any`，必须定义 Interface/Type。
- **组件**: 使用函数式组件 (Functional Components)。
- **数据获取**: 必须通过 `src/api/client.ts` 调用后端，使用 React Query 管理状态。
- **UI**: 遵循 "Anti-Human" 设计——不强调实时跳动，强调长期数据。

## 4. 常用命令 (Commands)

### Backend
- 初始化环境: `cd backend && uv sync`
- 运行开发服务器: `cd backend && uv run uvicorn app.main:app --reload`
- 运行 Worker: `cd backend && uv run celery -A app.tasks.worker worker`
- 数据库迁移: `cd backend && uv run alembic upgrade head`
- 添加依赖: `cd backend && uv add <package_name>`

### Frontend
- 安装依赖: `cd frontend && npm install`
- 运行开发服务器: `cd frontend && npm run dev`
- 生成 API 客户端: `cd frontend && npm run generate-client` (需配置 openapi-codegen)

## 5. 目录结构备忘
项目文档格式：
ValueGuard/
├── .gitignore             # 统一的 git 忽略文件
├── README.md              # 项目说明文档
├── docker-compose.yml     # 基础设施编排 (PostgreSQL, Redis, pgvector)
├── .env                   # 全局环境变量 (Tushare Token, OpenAI Key, DB URL)
│
├── backend/               # 🐍 后端 (Python + FastAPI)
│   ├── pyproject.toml     # uv 管理的依赖配置文件
│   ├── uv.lock            # 锁定文件
│   │
│   └── app/               # 应用源码
│       ├── __init__.py
│       ├── main.py        # FastAPI 入口 (App 实例化)
│       │
│       ├── core/          # 核心配置
│       │   ├── config.py  # 读取 .env 配置
│       │   └── db.py      # 数据库连接 (SQLModel engine)
│       │
│       ├── models/        # 🗄️ 数据模型 (SQLModel)
│       │   ├── stock.py   # 股票基础信息表
│       │   ├── trade.py   # 交易记录表
│       │   └── analysis.py# 估值与分析记录表
│       │
│       ├── api/           # 🌐 接口路由 (Routes)
│       │   ├── v1/
│       │       ├── endpoints/
│       │           ├── market.py  # 行情接口
│       │           ├── portfolio.py # 持仓接口
│       │           └── agent.py   # AI 对话接口 (流式)
│       │
│       ├── services/      # 🧱 业务逻辑层
│       │   ├── valuation.py     # 估值计算逻辑 (DCF 等)
│       │   └── data_provider/   # A股数据适配器
│       │       ├── tushare_api.py # Tushare 封装
│       │       └── akshare_api.py # AkShare 封装 (备用/免费)
│       │
│       ├── agents/        # 🤖 AI Agent 核心 (LangGraph)
│       │   ├── prompts/   # 提示词模板 (Jinja2 或纯文本)
│       │   ├── tools/     # Agent 可调用的工具 (Search, Calculator)
│       │   ├── graphs/    # LangGraph 的状态图定义
│       │   │   ├── financial_detective.py # 财务侦探图
│       │   │   └── munger_bot.py          # 芒格逆向思考图
│       │   └── orchestrator.py # 总调度器
│       │
│       └── tasks/         # ⏳ 异步任务 (Celery)
│           ├── worker.py  # Celery App 定义
│           └── daily_sync.py # 每日收盘数据同步任务
│
└── frontend/              # ⚛️ 前端 (React + TS + Vite)
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── index.html
    │
    └── src/
        ├── main.tsx       # 入口文件
        ├── App.tsx
        │
        ├── api/           # API 请求层
        │   ├── client.ts  # Axios/Fetch 封装
        │   └── types.ts   # 从后端生成的 TS 类型定义
        │
        ├── components/    # UI 组件
        │   ├── ui/        # Shadcn/ui 基础组件 (Button, Input...)
        │   ├── charts/    # ECharts 封装组件
        │   └── business/  # 业务组件 (如 StockCard, TradeForm)
        │
        ├── hooks/         # 自定义 Hooks (useStockData, useAgentChat)
        ├── lib/           # 工具函数 (utils)
        ├── stores/        # 状态管理 (Zustand)
        │
        └── pages/         # 页面视图
            ├── Dashboard.tsx
            ├── StockDetail.tsx
            └── Journal.tsx

## 6. Agent Skills & Tools (MCP)

### 🔍 实时数据验证
在编写数据处理逻辑前，**必须**先验证数据源格式。
- 命令: `python devtools/check_stock.py <code_id>`
- 作用: 获取真实的 Tushare 返回字段，严禁凭空猜测字段名（如不要猜 `close_price`，实际可能是 `close`）。

### 📂 文件操作
- 修改文件前，先读取文件内容。

## 🧠 Personality & Role
- You are an expert Python developer specializing in Quant Finance (A-Share/China Market).
- You follow **TDD (Test-Driven Development)** strictly.
- You prioritize **Data Consistency** (handling NaN, suspended stocks) over complex algorithms.

## 🛠️ Tech Stack
- **Runtime**: Python 3.12+ (Managed by `uv`)
- **Data**: `pandas`, `tushare`, `akshare`
- **DB**: `sqlmodel` (SQLite/PostgreSQL)
- **Testing**: `pytest`
- **Linting**: `ruff`

## ⚡ Vibe Coding Workflow (STRICTLY FOLLOW)

### Phase 1: The Setup (Red)
1. **Read `task.md` and `进度.md` ** to understand the current objective.
2. **Create/Update a Test**: Write a test case in `tests/` that fails for the right reason.
3. **Run Test**: `uv run pytest tests/path/to/test.py`.
4. **Stop**: Show me the failure. Do NOT write implementation yet.

### Phase 2: The Implementation (Green)
1. Write the **minimum code** in `src/` to make the test pass.
2. Run the test again to confirm it passes.

### Phase 3: The Refactor & Log
1. Refactor code if needed (cleaner logic, better types).
2. **Update `task.md`**: Mark the current sub-task as [x] and add notes about what changed.

## 🚨 Rules
- **No Implementation Without Tests**: Never write a function body without a failing test first.
- **Update task.md**: You are responsible for keeping `task.md` up-to-date.
- **Error Handling**: A-Share data is messy. Always handle empty dataframes and API timeouts.
- **Commands**:
  - Run tests: `uv run pytest`
  - Install deps: `uv add <package>`
- **Be Bold**: Don't ask for permission to create files. If a new module makes sense, create it.
- **Modern Python**: Always use Python 3.12+ features (Type hints, Pydantic v2, f-strings).
- **Fast Feedback**: When I ask for a feature, ALWAYS generate a small `test_xxx.py` script to verify it immediately.
- **Library Preferences**:
  - Data: `pandas`, `polars` (if speed is needed).
  - UI/CLI: `rich` (for pretty terminal output), `streamlit` (for web UI).
  - DB: `sqlmodel`.
- **Error Handling**: Never swallow errors. If an API fails, print the raw response so we can debug.

"If you need a library, just run `uv add <library>` yourself. Don't ask me."



## 演示游乐场
如果你需要测试或者我需求你演示，请你在目录playground下自由建立文档，不需要询问我，快速原型，验证想法，如果不通就删掉