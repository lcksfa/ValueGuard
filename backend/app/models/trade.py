#!/usr/bin/env python3
"""
交易记录模型
包含：TradeJournal, 以及相关的枚举和Pydantic模型
"""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, Dict, Any, List, TYPE_CHECKING
from sqlalchemy import Column, String, Text, Integer, DECIMAL, Date, DateTime, ForeignKey, JSON, Boolean
from sqlmodel import SQLModel, Field, Relationship
from pydantic import BaseModel, Field as PydanticField

if TYPE_CHECKING:
    from .stock import StockProfile


class StrategyType(str, Enum):
    """交易策略类型"""
    CIGARETTE_BUTT = "烟蒂股"  # 格雷厄姆烟蒂股投资法
    DISTRESSED_REVERSAL = "困境反转"  # 芒格的困境反转策略
    LONG_TERM_COMPOUND = "长期复利"  # 巴菲特长期持有复利
    SPECIAL_SITUATION = "特殊情况"  # 格雷厄姆特殊情况投资
    GROWTH_AT_REASONABLE_PRICE = "合理价格成长"  # GARP 策略


class TradeType(str, Enum):
    """交易类型"""
    BUY = "买入"
    SELL = "卖出"


# ============== SQLModel 模型定义 ==============

class TradeJournal(SQLModel, table=True):
    """交易记录表"""
    __tablename__ = "trade_journals"

    id: Optional[int] = Field(default=None, primary_key=True)

    # 关联信息
    stock_id: int = Field(foreign_key="stock_profiles.id", description="股票档案ID")

    # 交易信息
    trade_type: TradeType = Field(description="交易类型")
    trade_date: date = Field(description="交易日期")
    price: Decimal = Field(max_digits=20, decimal_places=4, description="成交价格")
    quantity: int = Field(description="成交数量")

    # 费用计算
    commission: Decimal = Field(max_digits=20, decimal_places=4, default=0, description="佣金")
    stamp_tax: Decimal = Field(max_digits=20, decimal_places=4, default=0, description="印花税")
    other_fees: Decimal = Field(max_digits=20, decimal_places=4, default=0, description="其他费用")
    total_cost: Decimal = Field(max_digits=20, decimal_places=4, description="总成本")

    # 投资决策信息
    strategy_tag: StrategyType = Field(description="策略标签")
    thesis_content: str = Field(sa_column=Column(Text), description="投资论点/决策理由")
    position_size_pct: Optional[Decimal] = Field(max_digits=5, decimal_places=2, description="仓位比例(%)")

    # 情绪分析
    emotion_score: Optional[int] = Field(ge=1, le=10, description="情绪评分 (1-10, 1最恐慌, 10最贪婪)")
    emotion_notes: Optional[str] = Field(description="情绪说明")

    # 关联记录 (买入时关联对应的卖出记录，用于分析)
    related_buy_trade_id: Optional[int] = Field(description="关联的买入记录ID (卖出时使用)")
    related_sell_trade_id: Optional[int] = Field(description="关联的卖出记录ID (买入时后填)")

    # 元数据
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
    notes: Optional[str] = Field(sa_column=Column(Text), description="备注")

    # 关系 - 在stock.py中定义反向关系
    # stock: StockProfile = Relationship(back_populates="trades")


# ============== Pydantic 模型 (用于 API 输入/输出) ==============

class TradeJournalCreate(BaseModel):
    """创建交易记录的输入模型"""
    stock_id: int = PydanticField(..., description="股票档案ID")
    trade_type: TradeType = PydanticField(..., description="交易类型")
    trade_date: date = PydanticField(..., description="交易日期")
    price: Decimal = PydanticField(..., description="成交价格")
    quantity: int = PydanticField(..., description="成交数量")
    commission: Decimal = PydanticField(default=0, description="佣金")
    stamp_tax: Decimal = PydanticField(default=0, description="印花税")
    other_fees: Decimal = PydanticField(default=0, description="其他费用")
    strategy_tag: StrategyType = PydanticField(..., description="策略标签")
    thesis_content: str = PydanticField(..., description="投资论点/决策理由")
    position_size_pct: Optional[Decimal] = PydanticField(None, description="仓位比例(%)")
    emotion_score: Optional[int] = PydanticField(None, ge=1, le=10, description="情绪评分")
    emotion_notes: Optional[str] = PydanticField(None, description="情绪说明")
    related_buy_trade_id: Optional[int] = PydanticField(None, description="关联的买入记录ID")
    notes: Optional[str] = PydanticField(None, description="备注")


class TradeJournalUpdate(BaseModel):
    """更新交易记录的输入模型"""
    trade_type: Optional[TradeType] = PydanticField(None, description="交易类型")
    trade_date: Optional[date] = PydanticField(None, description="交易日期")
    price: Optional[Decimal] = PydanticField(None, description="成交价格")
    quantity: Optional[int] = PydanticField(None, description="成交数量")
    commission: Optional[Decimal] = PydanticField(None, description="佣金")
    stamp_tax: Optional[Decimal] = PydanticField(None, description="印花税")
    other_fees: Optional[Decimal] = PydanticField(None, description="其他费用")
    strategy_tag: Optional[StrategyType] = PydanticField(None, description="策略标签")
    thesis_content: Optional[str] = PydanticField(None, description="投资论点/决策理由")
    position_size_pct: Optional[Decimal] = PydanticField(None, description="仓位比例(%)")
    emotion_score: Optional[int] = PydanticField(None, ge=1, le=10, description="情绪评分")
    emotion_notes: Optional[str] = PydanticField(None, description="情绪说明")
    related_buy_trade_id: Optional[int] = PydanticField(None, description="关联的买入记录ID")
    related_sell_trade_id: Optional[int] = PydanticField(None, description="关联的卖出记录ID")
    notes: Optional[str] = PydanticField(None, description="备注")


class TradeJournalResponse(BaseModel):
    """交易记录响应模型"""
    id: int
    stock_id: int
    trade_type: TradeType
    trade_date: date
    price: Decimal
    quantity: int
    commission: Decimal
    stamp_tax: Decimal
    other_fees: Decimal
    total_cost: Decimal
    strategy_tag: StrategyType
    thesis_content: str
    position_size_pct: Optional[Decimal]
    emotion_score: Optional[int]
    emotion_notes: Optional[str]
    related_buy_trade_id: Optional[int]
    related_sell_trade_id: Optional[int]
    created_at: datetime
    notes: Optional[str]

    # 计算字段
    total_amount: Decimal
    profit_loss: Optional[Decimal] = None
    profit_loss_pct: Optional[Decimal] = None

    # 关联的股票信息
    stock: Optional[Dict[str, str]] = None


if __name__ == "__main__":
    # 简单的模型验证测试
    print("🔍 测试交易记录模型创建")

    try:
        # 测试创建交易记录
        trade_create = TradeJournalCreate(
            stock_id=1,
            trade_type=TradeType.BUY,
            trade_date=date.today(),
            price=Decimal("1800.00"),
            quantity=100,
            commission=Decimal("5.00"),
            strategy_tag=StrategyType.LONG_TERM_COMPOUND,
            thesis_content="基于强大的品牌护城河和长期增长潜力，在合理价格买入",
            position_size_pct=Decimal("5.0"),
            emotion_score=3,
            emotion_notes="市场情绪相对理性，符合价值投资买入时机"
        )
        total_amount = trade_create.price * trade_create.quantity
        print(f"✅ 交易记录模型创建成功，交易金额: {total_amount:,.2f}")

    except Exception as e:
        print(f"❌ 模型验证失败: {e}")
        import traceback
        traceback.print_exc()