这是一个非常专业且明智的决定。在 AI 辅助开发的模式下，**“契约优先 (Contract-First)”** 的开发模式效率最高。只要我们定义好了前后端交互的数据结构（API 接口文档），AI 就能分别快速生成前端组件代码和后端逻辑代码，最后无缝对接。

针对 **ValueGuard (MVP Phase 1)**，为了贯彻“反人性设计”和“价值投资流程”，我为你设计了以下 **API 交互方案 (API Schema)**。

---

### 🛠️ Phase 1: 前后端交互协议 (API Spec)

我们采用 RESTful 风格，数据格式为 JSON。

#### 1. 核心仪表盘 (Dashboard) - "去行情化"首页
**设计意图**：前端不请求任何“分时图”接口，而是请求“安全边际”列表。

*   **GET** `/api/v1/dashboard/safety-rankings`
    *   **描述**：获取观察池中的股票，按安全边际（(内在价值-现价)/内在价值）从高到低排序。
    *   **响应 (Response)**:
        ```json
        [
          {
            "symbol": "00700.HK",
            "name": "腾讯控股",
            "current_price": 298.5,  // MVP阶段暂时手动录入或模拟
            "intrinsic_value": 450.0, // 来自最近一次估值记录
            "safety_margin": 0.33,    // (450-298.5)/450 = 33%
            "status": "SAFE",         // 枚举: SAFE(绿色), WATCH(黄色), OVERVALUED(红色)
            "moat_rating": "WIDE"     // 护城河: WIDE, NARROW, NONE
          },
          // ... 其他股票
        ]
        ```

#### 2. 标的管理与尽调 (Stock Profile & Due Diligence)
**设计意图**：强制完成 Checklist 才能解锁交易。

*   **GET** `/api/v1/stocks/{symbol}/profile`
    *   **描述**：获取个股基础信息及 Checklist 完成状态。
    *   **响应**:
        ```json
        {
          "symbol": "600519.SH",
          "name": "贵州茅台",
          "industry": "白酒",
          "checklist_progress": 80, // 完成度百分比
          "checklist_status": {
            "is_management_honest": true,
            "is_debt_manageable": true,
            "is_cashflow_positive": true,
            "do_i_understand_business": true,
            "is_price_reasonable": false // 这一项没勾选，将导致无法买入
          }
        }
        ```

*   **PUT** `/api/v1/stocks/{symbol}/checklist`
    *   **描述**：更新检查清单状态。
    *   **请求 (Request)**:
        ```json
        {
          "key": "is_price_reasonable",
          "value": true
        }
        ```

#### 3. 估值引擎 (Valuation Engine)
**设计意图**：记录内在价值，这是计算安全边际的锚点。

*   **POST** `/api/v1/valuations`
    *   **描述**：新增一条估值记录。
    *   **请求**:
        ```json
        {
          "symbol": "AAPL",
          "model_type": "DCF_GROWTH", // 模型类型
          "valuation_date": "2023-10-27",
          "intrinsic_value": 180.5,
          "assumptions": {            // 存储关键假设，便于未来复盘
            "growth_rate": 0.15,
            "discount_rate": 0.10,
            "terminal_multiple": 20
          }
        }
        ```

#### 4. 交易与冷静期 (Trade & Cool-down) - **核心逻辑**
**设计意图**：这是后端逻辑最重的地方。前端发起买入请求时，后端会检查 Checklist 和 估值状态。

*   **POST** `/api/v1/trades`
    *   **描述**：提交一笔交易记录。
    *   **请求**:
        ```json
        {
          "symbol": "MSFT",
          "action": "BUY",      // BUY 或 SELL
          "price": 330.0,
          "quantity": 100,
          "strategy_tag": "GARP", // 策略标签：成长、烟蒂、困境反转等
          "thesis": "云业务增长超预期，且AI变现能力强...", // 必填！决策理由
          "emotion_score": 3      // 1-5分，记录当时情绪（可选）
        }
        ```
    *   **后端逻辑检查 (Middleware/Service Layer)**:
        1.  检查 `action` 是否为 `BUY`。
        2.  如果是 `BUY`，查询该股票的 `checklist_status`。
        3.  如果 Checklist 未全部完成 (或核心项未完成)。
        4.  **拒绝交易**，返回 `403 Forbidden`。

    *   **失败响应 (403)**:
        ```json
        {
          "error_code": "DUE_DILIGENCE_INCOMPLETE",
          "message": "冷静！你尚未完成该公司的尽职调查清单。",
          "missing_items": ["is_price_reasonable"] // 告诉前端缺哪一项，前端弹窗提示
        }
        ```
    *   **成功响应 (201)**:
        ```json
        {
          "trade_id": 1024,
          "status": "recorded",
          "message": "交易已记录，请坚守你的逻辑。"
        }
        ```

---

### 💡 给 AI 协同开发的 Prompt 建议

既然我们已经定好了协议，你可以用以下指令分别指导 AI 进行开发：

#### 1. 指导后端开发 (Python/FastAPI)
> "作为后端工程师，请基于 FastAPI 和 SQLAlchemy 实现 ValueGuard 的 API。
> 请参考以下 API Schema 定义（附上上面的 JSON 结构）。
> **重点要求**：在实现 `POST /trades` 接口时，必须加入逻辑校验——如果用户是买入操作 (`BUY`)，必须检查该股票关联的 Checklist 是否已完成，否则抛出 403 异常，并返回具体的错误信息。"

#### 2. 指导前端开发 (React/Vue)
> "作为前端工程师，请实现 ValueGuard 的交易录入组件。
> **交互逻辑**：用户点击“记录买入”按钮时，调用 `POST /trades` 接口。
> **错误处理**：如果接口返回 403 错误 (DUE_DILIGENCE_INCOMPLETE)，请不要只显示红框报错，而是弹出一个全屏遮罩模态框 (Modal)，显示“冷静期警告”，并列出用户未完成的 Checklist 项目，引导用户去完成尽调。"

### 👨‍💼 PM 建议：下一步行动

**你现在的任务清单更新为：**

1.  **确认数据模型 (Data Model)**：根据上述 API，我们需要定义 `Stock`, `Valuation`, `Trade` 三个核心 Class/Table。
2.  **生成 Swagger 文档**：直接让 AI 写一段 FastAPI 代码，自动生成 `/docs` 文档，这样你就可以在浏览器里测试接口了。
