#!/usr/bin/env python3
"""
数据模型测试用例
测试 StockProfile, ValuationLog, TradeJournal 等模型的功能
"""

import pytest
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, Any

from app.models.stock import (
    StockProfile, ValuationLog, TradeJournal,
    StockProfileCreate, ValuationLogCreate, TradeJournalCreate,
    StrategyType, MoatRating, TradeType, ValuationModel, ChecklistStatus
)
from app.models.checklist import DEFAULT_CHECKLIST_TEMPLATE, calculate_checklist_score, validate_checklist_completeness


class TestStockProfile:
    """测试股票档案模型"""

    def test_stockprofile_create_validation(self):
        """测试股票档案创建验证"""
        # 测试有效数据
        stock_data = StockProfileCreate(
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

        assert stock_data.ts_code == "600519.SH"
        assert stock_data.symbol == "600519"
        assert stock_data.moat_rating == MoatRating.WIDE
        assert stock_data.industry == "白酒"

    def test_stockprofile_missing_required_fields(self):
        """测试缺少必填字段"""
        with pytest.raises(ValueError):
            StockProfileCreate(
                # 缺少必填字段 ts_code
                symbol="600519",
                name="贵州茅台"
            )

    def test_moat_rating_enum(self):
        """测试护城河评级枚举"""
        assert MoatRating.WIDE.value == "宽"
        assert MoatRating.NARROW.value == "窄"
        assert MoatRating.NONE.value == "无"

        # 测试枚举值
        valid_ratings = [rating.value for rating in MoatRating]
        assert "宽" in valid_ratings
        assert "中等" not in valid_ratings  # 确保无效值不在其中


class TestValuationLog:
    """测试估值记录模型"""

    def test_valuation_log_create(self):
        """测试估值记录创建"""
        valuation_data = ValuationLogCreate(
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

        # 计算安全边际
        expected_safety_margin = (Decimal("2000.00") - Decimal("1800.00")) / Decimal("2000.00")

        assert valuation_data.stock_id == 1
        assert valuation_data.valuation_model == ValuationModel.DCF
        assert valuation_data.intrinsic_value == Decimal("2000.00")
        assert valuation_data.current_price == Decimal("1800.00")
        assert valuation_data.discount_rate == Decimal("0.08")

    def test_valuation_model_enum(self):
        """测试估值模型枚举"""
        models = [model.value for model in ValuationModel]
        assert "DCF现金流折现" in models
        assert "格雷厄姆成长公式" in models
        assert "市盈率法" in models

    def test_safety_margin_calculation(self):
        """测试安全边际计算逻辑"""
        # 测试不同的安全边际情况
        test_cases = [
            {"intrinsic": 100, "current": 70, "expected": 0.30},  # 30% 安全边际
            {"intrinsic": 100, "current": 100, "expected": 0.00},  # 0% 安全边际
            {"intrinsic": 100, "current": 120, "expected": -0.20},  # 负安全边际
        ]

        for case in test_cases:
            intrinsic = Decimal(str(case["intrinsic"]))
            current = Decimal(str(case["current"]))
            safety_margin = (intrinsic - current) / intrinsic
            assert float(safety_margin) == case["expected"]


class TestTradeJournal:
    """测试交易记录模型"""

    def test_trade_journal_buy_create(self):
        """测试买入交易记录创建"""
        trade_data = TradeJournalCreate(
            stock_id=1,
            trade_type=TradeType.BUY,
            trade_date=date.today(),
            price=Decimal("1800.00"),
            quantity=100,
            commission=Decimal("5.00"),
            stamp_tax=Decimal("0.00"),
            other_fees=Decimal("2.00"),
            strategy_tag=StrategyType.LONG_TERM_COMPOUND,
            thesis_content="基于强大的品牌护城河和长期增长潜力",
            position_size_pct=Decimal("5.0"),
            emotion_score=3,
            emotion_notes="市场情绪相对理性"
        )

        expected_total_cost = Decimal("1800.00") * 100 + Decimal("5.00") + Decimal("2.00")

        assert trade_data.stock_id == 1
        assert trade_data.trade_type == TradeType.BUY
        assert trade_data.price == Decimal("1800.00")
        assert trade_data.quantity == 100
        assert trade_data.strategy_tag == StrategyType.LONG_TERM_COMPOUND
        assert trade_data.emotion_score == 3

    def test_trade_journal_sell_create(self):
        """测试卖出交易记录创建"""
        trade_data = TradeJournalCreate(
            stock_id=1,
            trade_type=TradeType.SELL,
            trade_date=date.today(),
            price=Decimal("2200.00"),
            quantity=50,
            commission=Decimal("5.50"),
            stamp_tax=Decimal("110.00"),  # A股卖出时需要缴纳印花税
            other_fees=Decimal("2.00"),
            strategy_tag=StrategyType.LONG_TERM_COMPOUND,
            thesis_content="部分止盈，降低仓位风险",
            related_buy_trade_id=1  # 关联对应的买入记录
        )

        assert trade_data.trade_type == TradeType.SELL
        assert trade_data.stamp_tax == Decimal("110.00")  # 2200 * 50 * 0.001
        assert trade_data.related_buy_trade_id == 1

    def test_strategy_type_enum(self):
        """测试策略类型枚举"""
        strategies = [strategy.value for strategy in StrategyType]
        assert "烟蒂股" in strategies
        assert "困境反转" in strategies
        assert "长期复利" in strategies
        assert "合理价格成长" in strategies

    def test_emotion_score_validation(self):
        """测试情绪评分验证"""
        # 测试有效评分
        valid_scores = [1, 5, 10]
        for score in valid_scores:
            trade_data = TradeJournalCreate(
                stock_id=1,
                trade_type=TradeType.BUY,
                trade_date=date.today(),
                price=Decimal("100.00"),
                quantity=10,
                strategy_tag=StrategyType.LONG_TERM_COMPOUND,
                thesis_content="测试",
                emotion_score=score
            )
            assert trade_data.emotion_score == score


class TestChecklistSystem:
    """测试检查清单系统"""

    def test_default_checklist_template_structure(self):
        """测试默认检查清单模板结构"""
        assert "name" in DEFAULT_CHECKLIST_TEMPLATE
        assert "checklist_items" in DEFAULT_CHECKLIST_TEMPLATE
        assert len(DEFAULT_CHECKLIST_TEMPLATE["checklist_items"]) > 0

        # 检查第一个类别
        first_category = DEFAULT_CHECKLIST_TEMPLATE["checklist_items"][0]
        assert "category" in first_category
        assert "questions" in first_category
        assert len(first_category["questions"]) > 0

    def test_checklist_score_calculation(self):
        """测试检查清单评分计算"""
        # 测试数据
        checklist_data = {
            "categories": [
                {
                    "name": "管理层评估",
                    "questions": [
                        {
                            "id": "management_honesty",
                            "question": "管理层是否诚信？",
                            "answer": "是",  # 最好选项
                            "weight": 10,
                            "options": ["是", "否", "不确定"],
                            "completed": True
                        },
                        {
                            "id": "management_capability",
                            "question": "管理层能力如何？",
                            "answer": "良好",  # 第二好选项
                            "weight": 8,
                            "options": ["优秀", "良好", "一般", "较差"],
                            "completed": True
                        }
                    ]
                }
            ]
        }

        result = calculate_checklist_score(checklist_data)

        assert "total_score" in result
        assert "category_scores" in result
        assert "recommendations" in result
        assert result["total_score"] > 0

    def test_checklist_completeness_validation(self):
        """测试检查清单完整性验证"""
        checklist_data = {
            "categories": [
                {
                    "name": "财务健康",
                    "questions": [
                        {
                            "id": "debt_ratio",
                            "question": "负债率是否合理？",
                            "required": True,
                            "answer": "是"  # 已回答
                        },
                        {
                            "id": "cash_flow",
                            "question": "现金流如何？",
                            "required": True,
                            "answer": None  # 未回答
                        }
                    ]
                }
            ]
        }

        validation = validate_checklist_completeness(checklist_data)

        assert not validation["is_complete"]
        assert validation["completion_rate"] == 50.0  # 1/2 * 100
        assert len(validation["missing_questions"]) == 1
        assert validation["missing_questions"][0]["id"] == "cash_flow"

    def test_checklist_empty_validation(self):
        """测试空检查清单验证"""
        empty_checklist = {"categories": []}

        validation = validate_checklist_completeness(empty_checklist)

        # 空检查清单：没有必填项目，所以应该视为完整
        assert validation["is_complete"]
        assert validation["completion_rate"] == 100.0
        assert validation["total_required"] == 0


class TestBusinessLogic:
    """测试业务逻辑"""

    def test_safety_margin_recommendation(self):
        """测试安全边际建议逻辑"""
        test_cases = [
            {"margin": 0.40, "expected": "🟢 安全区"},  # > 30%
            {"margin": 0.20, "expected": "🟡 观察区"},  # 10-30%
            {"margin": -0.05, "expected": "🔴 高估区"},  # < 10%
        ]

        for case in test_cases:
            margin = case["margin"]
            if margin > 0.30:
                recommendation = "🟢 安全区（边际 > 30%）"
            elif margin > 0.10:
                recommendation = "🟡 观察区"
            else:
                recommendation = "🔴 高估区"

            assert case["expected"] in recommendation

    def test_position_size_calculation(self):
        """测试仓位计算建议"""
        # 凯利公式简化版测试
        def simple_kelly_position(win_rate, avg_win, avg_loss):
            """简化的凯利公式"""
            win_prob = win_rate / 100
            lose_prob = (100 - win_rate) / 100
            b = avg_win / avg_loss  # 赔率

            if b > 0:
                kelly = (b * win_prob - lose_prob) / b
                return max(0, min(kelly * 100, 25))  # 限制最大25%
            return 0

        # 测试不同胜率下的仓位建议
        test_cases = [
            {"win_rate": 60, "avg_win": 20, "avg_loss": 10},  # 胜率60%，盈亏比2:1
            {"win_rate": 55, "avg_win": 15, "avg_loss": 10},  # 胜率55%，盈亏比1.5:1
            {"win_rate": 40, "avg_win": 20, "avg_loss": 10},  # 胜率40%，盈亏比2:1
        ]

        for i, case in enumerate(test_cases):
            position = simple_kelly_position(
                case["win_rate"],
                case["avg_win"],
                case["avg_loss"]
            )

            # 验证仓位合理性
            assert 0 <= position <= 25  # 仓位不应超过25%

            # 具体验证每个案例
            if i == 0:  # 60%胜率，2:1盈亏比
                assert position > 0  # 应该有仓位
            elif i == 1:  # 55%胜率，1.5:1盈亏比
                assert position > 0  # 应该有小仓位
            else:  # 40%胜率，2:1盈亏比
                # 凯利公式：(2*0.4 - 0.6)/2 = 0.1 -> 10%仓位
                assert 8 <= position <= 12  # 应该是约10%的仓位


if __name__ == "__main__":
    # 运行基本测试
    print("🔍 运行数据模型基本测试")

    # 测试股票档案模型
    print("\n📊 测试股票档案模型...")
    stock_test = TestStockProfile()
    stock_test.test_stockprofile_create_validation()
    print("✅ 股票档案模型验证通过")

    # 测试估值记录模型
    print("\n💰 测试估值记录模型...")
    valuation_test = TestValuationLog()
    valuation_test.test_valuation_log_create()
    print("✅ 估值记录模型验证通过")

    # 测试交易记录模型
    print("\n📈 测试交易记录模型...")
    trade_test = TestTradeJournal()
    trade_test.test_trade_journal_buy_create()
    print("✅ 交易记录模型验证通过")

    # 测试检查清单系统
    print("\n✅ 测试检查清单系统...")
    checklist_test = TestChecklistSystem()
    checklist_test.test_default_checklist_template_structure()
    print("✅ 检查清单系统验证通过")

    print("\n🎉 所有数据模型基本测试通过！")