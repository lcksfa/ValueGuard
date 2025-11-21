# 📝 Current Task: [任务名称，例如：实现 K 线数据获取服务]

## 🎯 Objective
简短描述我们要解决什么问题。
(例如：从 Tushare 获取日线数据，清洗并存入数据库，需处理停牌情况。)

## ✅ Progress (Checklist)
- [x] 创建基础的数据模型 (Model)
- [ ] **[Current Focus]** 编写获取数据的 Service 函数
- [ ] 编写测试用例覆盖 API 异常情况
- [ ] 集成到 CLI 命令中

## 🧠 Context / Notes
- Tushare Token 已经在 `.env` 中配置。
- 注意：Tushare 的 `trade_date` 是字符串格式 'YYYYMMDD'，我们需要转成 `date` 对象。
- 之前的测试 `tests/test_models.py` 已经通过。

## 📋 Next Steps
1. Define `fetch_daily_kline` in `services/data_fetcher.py`.
2. Mock the Tushare API response in tests.
