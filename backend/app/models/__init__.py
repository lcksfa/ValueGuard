#!/usr/bin/env python3
"""
Models 模块初始化文件
导出所有的数据模型
"""

# 导入所有的 SQLModel 模型
from .stock import StockProfile
from .trade import TradeJournal
from .analysis import ValuationLog, ChecklistTemplate

# 导入所有的枚举类型
from .trade import StrategyType, TradeType
from .analysis import MoatRating, ChecklistStatus, ValuationModel

# 导入所有的 Pydantic 模型
from .stock import (
    StockProfileCreate,
    StockProfileUpdate,
    StockProfileResponse,
)

from .trade import (
    TradeJournalCreate,
    TradeJournalUpdate,
    TradeJournalResponse,
)

from .analysis import (
    ValuationLogCreate,
    ValuationLogUpdate,
    ValuationLogResponse,
    ChecklistTemplateCreate,
    ChecklistTemplateUpdate,
    ChecklistTemplateResponse,
    ChecklistItem,
)

# 导出所有模型
__all__ = [
    # SQLModel 模型
    "StockProfile",
    "TradeJournal",
    "ValuationLog",
    "ChecklistTemplate",

    # 枚举类型
    "StrategyType",
    "TradeType",
    "MoatRating",
    "ChecklistStatus",
    "ValuationModel",

    # Pydantic 模型 - Stock
    "StockProfileCreate",
    "StockProfileUpdate",
    "StockProfileResponse",

    # Pydantic 模型 - Trade
    "TradeJournalCreate",
    "TradeJournalUpdate",
    "TradeJournalResponse",

    # Pydantic 模型 - Analysis
    "ValuationLogCreate",
    "ValuationLogUpdate",
    "ValuationLogResponse",
    "ChecklistTemplateCreate",
    "ChecklistTemplateUpdate",
    "ChecklistTemplateResponse",
    "ChecklistItem",
]

# 用于数据库表创建的模型列表
SQLMODEL_MODELS = [
    StockProfile,
    TradeJournal,
    ValuationLog,
    ChecklistTemplate,
]

if __name__ == "__main__":
    print("🔍 测试模型导入")
    try:
        # 测试导入所有模型
        print(f"✅ 成功导入 {len(SQLMODEL_MODELS)} 个SQLModel模型:")
        for model in SQLMODEL_MODELS:
            print(f"  - {model.__name__}")

        # 测试枚举
        print(f"✅ 成功导入枚举类型:")
        print(f"  - StrategyType: {[s.value for s in StrategyType]}")
        print(f"  - TradeType: {[t.value for t in TradeType]}")
        print(f"  - MoatRating: {[m.value for m in MoatRating]}")
        print(f"  - ChecklistStatus: {[c.value for c in ChecklistStatus]}")
        print(f"  - ValuationModel: {[v.value for v in ValuationModel]}")

    except Exception as e:
        print(f"❌ 模型导入失败: {e}")
        import traceback
        traceback.print_exc()