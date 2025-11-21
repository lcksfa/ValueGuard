#!/usr/bin/env python3
"""
估值与分析记录模型
包含：ValuationLog, ChecklistTemplate, 以及相关的枚举和Pydantic模型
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


class ChecklistStatus(str, Enum):
    """检查清单状态"""
    PENDING = "待检查"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    FAILED = "检查失败"


class ValuationModel(str, Enum):
    """估值模型类型"""
    DCF = "DCF现金流折现"
    GRAHAM_FORMULA = "格雷厄姆成长公式"
    ASSET_BASED = "资产基础法"
    EARNINGS_POWER = "盈利能力法"
    PE_RATIO = "市盈率法"
    PB_RATIO = "市净率法"


class MoatRating(str, Enum):
    """护城河评级"""
    WIDE = "宽"      # 宽护城河
    NARROW = "窄"    # 窄护城河
    NONE = "无"      # 无护城河


# ============== SQLModel 模型定义 ==============

class ValuationLog(SQLModel, table=True):
    """估值记录表"""
    __tablename__ = "valuation_logs"

    id: Optional[int] = Field(default=None, primary_key=True)

    # 关联信息
    stock_id: int = Field(foreign_key="stock_profiles.id", description="股票档案ID")

    # 估值信息
    valuation_model: ValuationModel = Field(description="估值模型类型")
    intrinsic_value: Decimal = Field(max_digits=20, decimal_places=4, description="内在价值")
    current_price: Decimal = Field(max_digits=20, decimal_places=4, description="评估时当前价格")
    safety_margin: Decimal = Field(max_digits=10, decimal_places=4, description="安全边际百分比")

    # 关键假设参数
    discount_rate: Optional[Decimal] = Field(max_digits=10, decimal_places=4, description="折现率")
    growth_rate: Optional[Decimal] = Field(max_digits=10, decimal_places=4, description="增长率")
    terminal_growth_rate: Optional[Decimal] = Field(max_digits=10, decimal_places=4, description="永续增长率")
    years_projection: Optional[int] = Field(description="预测年数")

    # 估值参数 (JSON 格式存储不同模型的特定参数)
    valuation_params: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON), description="估值模型参数")

    # 分析说明
    analysis_notes: Optional[str] = Field(sa_column=Column(Text), description="分析说明")
    risk_factors: Optional[str] = Field(sa_column=Column(Text), description="风险因素")

    # 元数据
    valuation_date: date = Field(default_factory=date.today, description="估值日期")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
    is_current: bool = Field(default=True, description="是否为当前有效估值")

    # 关系
    stock: "StockProfile" = Relationship(back_populates="valuations")


class ChecklistTemplate(SQLModel, table=True):
    """检查清单模板表"""
    __tablename__ = "checklist_templates"

    id: Optional[int] = Field(default=None, primary_key=True)

    name: str = Field(description="模板名称")
    description: str = Field(description="模板描述")

    # 检查清单项目 (JSON 格式)
    checklist_items: Dict[str, Any] = Field(sa_column=Column(JSON), description="检查清单项目")

    # 元数据
    is_default: bool = Field(default=False, description="是否为默认模板")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")


# ============== Pydantic 模型 (用于 API 输入/输出) ==============

class ChecklistItem(BaseModel):
    """检查清单项目"""
    category: str = PydanticField(description="检查类别")
    question: str = PydanticField(description="检查问题")
    required: bool = PydanticField(default=True, description="是否必填")
    options: Optional[List[str]] = PydanticField(description="可选答案")
    answer: Optional[str] = PydanticField(None, description="用户答案")
    notes: Optional[str] = PydanticField(None, description="备注")
    completed: bool = PydanticField(default=False, description="是否完成")


class ValuationLogCreate(BaseModel):
    """创建估值记录的输入模型"""
    stock_id: int = PydanticField(..., description="股票档案ID")
    valuation_model: ValuationModel = PydanticField(..., description="估值模型类型")
    intrinsic_value: Decimal = PydanticField(..., description="内在价值")
    current_price: Decimal = PydanticField(..., description="当前价格")
    discount_rate: Optional[Decimal] = PydanticField(None, description="折现率")
    growth_rate: Optional[Decimal] = PydanticField(None, description="增长率")
    terminal_growth_rate: Optional[Decimal] = PydanticField(None, description="永续增长率")
    years_projection: Optional[int] = PydanticField(None, description="预测年数")
    analysis_notes: Optional[str] = PydanticField(None, description="分析说明")
    risk_factors: Optional[str] = PydanticField(None, description="风险因素")
    valuation_params: Optional[Dict[str, Any]] = PydanticField(default_factory=dict, description="估值模型参数")


class ValuationLogUpdate(BaseModel):
    """更新估值记录的输入模型"""
    valuation_model: Optional[ValuationModel] = PydanticField(None, description="估值模型类型")
    intrinsic_value: Optional[Decimal] = PydanticField(None, description="内在价值")
    current_price: Optional[Decimal] = PydanticField(None, description="当前价格")
    discount_rate: Optional[Decimal] = PydanticField(None, description="折现率")
    growth_rate: Optional[Decimal] = PydanticField(None, description="增长率")
    terminal_growth_rate: Optional[Decimal] = PydanticField(None, description="永续增长率")
    years_projection: Optional[int] = PydanticField(None, description="预测年数")
    analysis_notes: Optional[str] = PydanticField(None, description="分析说明")
    risk_factors: Optional[str] = PydanticField(None, description="风险因素")
    valuation_params: Optional[Dict[str, Any]] = PydanticField(None, description="估值模型参数")
    valuation_date: Optional[date] = PydanticField(None, description="估值日期")
    is_current: Optional[bool] = PydanticField(None, description="是否为当前有效估值")


class ChecklistTemplateCreate(BaseModel):
    """创建检查清单模板的输入模型"""
    name: str = PydanticField(..., description="模板名称")
    description: str = PydanticField(..., description="模板描述")
    checklist_items: Dict[str, Any] = PydanticField(..., description="检查清单项目")
    is_default: bool = PydanticField(default=False, description="是否为默认模板")


class ChecklistTemplateUpdate(BaseModel):
    """更新检查清单模板的输入模型"""
    name: Optional[str] = PydanticField(None, description="模板名称")
    description: Optional[str] = PydanticField(None, description="模板描述")
    checklist_items: Optional[Dict[str, Any]] = PydanticField(None, description="检查清单项目")
    is_default: Optional[bool] = PydanticField(None, description="是否为默认模板")


# ============== 响应模型 ==============

class ValuationLogResponse(BaseModel):
    """估值记录响应模型"""
    id: int
    stock_id: int
    valuation_model: ValuationModel
    intrinsic_value: Decimal
    current_price: Decimal
    safety_margin: Decimal
    discount_rate: Optional[Decimal]
    growth_rate: Optional[Decimal]
    terminal_growth_rate: Optional[Decimal]
    years_projection: Optional[int]
    valuation_params: Dict[str, Any]
    analysis_notes: Optional[str]
    risk_factors: Optional[str]
    valuation_date: date
    created_at: datetime
    is_current: bool

    # 关联的股票信息
    stock: Optional[Dict[str, str]] = None


class ChecklistTemplateResponse(BaseModel):
    """检查清单模板响应模型"""
    id: int
    name: str
    description: str
    checklist_items: Dict[str, Any]
    is_default: bool
    created_at: datetime
    updated_at: datetime


if __name__ == "__main__":
    # 简单的模型验证测试
    print("🔍 测试估值分析模型创建")

    try:
        # 测试创建估值记录
        valuation_create = ValuationLogCreate(
            stock_id=1,
            valuation_model=ValuationModel.DCF,
            intrinsic_value=Decimal("2000.00"),
            current_price=Decimal("1800.00"),
            discount_rate=Decimal("0.08"),
            growth_rate=Decimal("0.15"),
            terminal_growth_rate=Decimal("0.03"),
            years_projection=10,
            analysis_notes="基于强劲的品牌护城河和稳定的增长预期"
        )
        safety_margin = (valuation_create.intrinsic_value - valuation_create.current_price) / valuation_create.intrinsic_value
        print(f"✅ 估值模型创建成功，安全边际: {safety_margin:.2%}")

        # 测试创建检查清单模板
        checklist_create = ChecklistTemplateCreate(
            name="格雷厄姆价值投资检查清单",
            description="基于格雷厄姆价值投资原则的全面检查清单",
            checklist_items={
                "business": [
                    {"category": "商业模式", "question": "公司是否具有简单易懂的商业模式？", "required": True},
                    {"category": "商业模式", "question": "公司是否具有持续竞争优势？", "required": True}
                ],
                "financial": [
                    {"category": "财务健康", "question": "负债率是否低于50%？", "required": True},
                    {"category": "财务健康", "question": "连续5年ROE是否大于15%？", "required": True}
                ]
            }
        )
        print(f"✅ 检查清单模板创建成功: {checklist_create.name}")

    except Exception as e:
        print(f"❌ 模型验证失败: {e}")
        import traceback
        traceback.print_exc()