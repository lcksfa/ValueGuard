#!/usr/bin/env python3
"""
股票档案模型
包含：StockProfile 以及相关的Pydantic模型
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any, List, TYPE_CHECKING
from sqlalchemy import Column, JSON
from sqlmodel import SQLModel, Field, Relationship
from pydantic import BaseModel, Field as PydanticField

# 从其他模型文件导入需要的枚举
from .analysis import MoatRating, ChecklistStatus

if TYPE_CHECKING:
    from .trade import TradeJournal
    from .analysis import ValuationLog


# ============== SQLModel 模型定义 ==============

class StockProfile(SQLModel, table=True):
    """股票档案表"""
    __tablename__ = "stock_profiles"

    id: Optional[int] = Field(default=None, primary_key=True)

    # 基本信息
    ts_code: str = Field(index=True, unique=True, description="Tushare 标准代码 (如: 600519.SH)")
    symbol: str = Field(index=True, description="股票代码 (如: 600519)")
    name: str = Field(description="股票名称")
    exchange: str = Field(description="交易所")
    industry: str = Field(description="所属行业")
    sector: str = Field(description="所属板块")
    market: str = Field(description="市场类型 (主板/中小板/创业板)")

    # 价值投资相关
    moat_rating: MoatRating = Field(description="护城河评级")
    business_model: str = Field(description="商业模式描述")
    competitive_advantage: str = Field(description="竞争优势分析")

    # 检查清单状态
    checklist_status: ChecklistStatus = Field(default=ChecklistStatus.PENDING, description="检查清单状态")
    checklist_data: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON), description="检查清单详细数据")

    # 元数据
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
    is_active: bool = Field(default=True, description="是否启用")

    # 关系
    valuations: List["ValuationLog"] = Relationship(back_populates="stock")
    trades: List["TradeJournal"] = Relationship(back_populates="stock")


# ============== Pydantic 模型 (用于 API 输入/输出) ==============


class StockProfileCreate(BaseModel):
    """创建股票档案的输入模型"""
    ts_code: str = PydanticField(..., description="Tushare 标准代码")
    symbol: str = PydanticField(..., description="股票代码")
    name: str = PydanticField(..., description="股票名称")
    exchange: str = PydanticField(..., description="交易所")
    industry: str = PydanticField(..., description="所属行业")
    sector: str = PydanticField(..., description="所属板块")
    market: str = PydanticField(..., description="市场类型")
    moat_rating: MoatRating = PydanticField(..., description="护城河评级")
    business_model: str = PydanticField(..., description="商业模式描述")
    competitive_advantage: str = PydanticField(..., description="竞争优势分析")




class StockProfileUpdate(BaseModel):
    """更新股票档案的输入模型"""
    name: Optional[str] = PydanticField(None, description="股票名称")
    industry: Optional[str] = PydanticField(None, description="所属行业")
    sector: Optional[str] = PydanticField(None, description="所属板块")
    market: Optional[str] = PydanticField(None, description="市场类型")
    moat_rating: Optional[MoatRating] = PydanticField(None, description="护城河评级")
    business_model: Optional[str] = PydanticField(None, description="商业模式描述")
    competitive_advantage: Optional[str] = PydanticField(None, description="竞争优势分析")
    checklist_status: Optional[ChecklistStatus] = PydanticField(None, description="检查清单状态")
    checklist_data: Optional[Dict[str, Any]] = PydanticField(None, description="检查清单数据")
    is_active: Optional[bool] = PydanticField(None, description="是否启用")


# ============== 响应模型 ==============

class StockProfileResponse(BaseModel):
    """股票档案响应模型"""
    id: int
    ts_code: str
    symbol: str
    name: str
    exchange: str
    industry: str
    sector: str
    market: str
    moat_rating: MoatRating
    business_model: str
    competitive_advantage: str
    checklist_status: ChecklistStatus
    checklist_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    is_active: bool

    # 关联数据
    current_valuation: Optional[Dict[str, Any]] = None
    latest_trades: List[Dict[str, Any]] = []
    safety_margin: Optional[Decimal] = None




if __name__ == "__main__":
    # 简单的模型验证测试
    print("🔍 测试股票档案模型创建")

    # 测试创建股票档案
    try:
        stock_create = StockProfileCreate(
            ts_code="600519.SH",
            symbol="600519",
            name="贵州茅台",
            exchange="SSE",
            industry="白酒",
            sector="消费",
            market="主板",
            moat_rating=MoatRating.WIDE,
            business_model="高端白酒制造和销售",
            competitive_advantage="品牌护城河、渠道优势、品质优势"
        )
        print(f"✅ 股票档案模型创建成功: {stock_create.name}")

    except Exception as e:
        print(f"❌ 模型验证失败: {e}")
        import traceback
        traceback.print_exc()