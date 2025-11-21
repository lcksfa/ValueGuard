#!/usr/bin/env python3
"""
检查清单模板和数据
"""

from typing import Dict, Any, List
from datetime import datetime

# 默认价值投资检查清单模板
DEFAULT_CHECKLIST_TEMPLATE = {
    "name": "格雷厄姆价值投资检查清单",
    "description": "基于格雷厄姆和巴菲特投资原则的全面检查清单",
    "checklist_items": [
        {
            "category": "管理层评估",
            "questions": [
                {
                    "id": "management_honesty",
                    "question": "管理层是否诚信透明？",
                    "required": True,
                    "options": ["是", "否", "不确定"],
                    "weight": 10,
                    "description": "检查管理层历史诚信记录、信息披露透明度"
                },
                {
                    "id": "management_capability",
                    "question": "管理层是否有足够的专业能力？",
                    "required": True,
                    "options": ["优秀", "良好", "一般", "较差"],
                    "weight": 8,
                    "description": "评估管理层的行业经验、历史业绩"
                },
                {
                    "id": "shareholder_friendly",
                    "question": "管理层是否对股东友好？",
                    "required": True,
                    "options": ["非常友好", "友好", "一般", "不友好"],
                    "weight": 7,
                    "description": "分红政策、回购计划、投资者关系"
                }
            ]
        },
        {
            "category": "财务健康",
            "questions": [
                {
                    "id": "debt_ratio",
                    "question": "负债率是否在合理范围内？",
                    "required": True,
                    "options": ["低于30%", "30-60%", "60-80%", "超过80%"],
                    "weight": 10,
                    "description": "资产负债率 < 60% 为佳"
                },
                {
                    "id": "current_ratio",
                    "question": "流动比率是否充足？",
                    "required": True,
                    "options": ["> 2.0", "1.5-2.0", "1.0-1.5", "< 1.0"],
                    "weight": 6,
                    "description": "流动比率 > 1.5 为安全"
                },
                {
                    "id": "cash_flow",
                    "question": "经营性现金流是否稳定且为正？",
                    "required": True,
                    "options": ["稳定为正", "波动为正", "偶尔为负", "经常为负"],
                    "weight": 9,
                    "description": "过去5年现金流稳定性"
                },
                {
                    "id": "profit_consistency",
                    "question": "盈利是否持续稳定？",
                    "required": True,
                    "options": ["持续增长", "稳定盈利", "偶尔亏损", "经常亏损"],
                    "weight": 8,
                    "description": "过去5-10年盈利稳定性"
                }
            ]
        },
        {
            "category": "竞争优势",
            "questions": [
                {
                    "id": "moat_wide",
                    "question": "公司是否有宽阔的护城河？",
                    "required": True,
                    "options": ["宽阔护城河", "狭窄护城河", "无明显护城河", "无护城河"],
                    "weight": 10,
                    "description": "品牌、专利、网络效应、转换成本等"
                },
                {
                    "id": "market_position",
                    "question": "市场地位是否稳固？",
                    "required": True,
                    "options": ["行业龙头", "行业前三", "中等地位", "弱势地位"],
                    "weight": 7,
                    "description": "市场份额、行业排名"
                },
                {
                    "id": "pricing_power",
                    "question": "是否具有定价权？",
                    "required": True,
                    "options": ["强定价权", "一定定价权", "定价权有限", "无定价权"],
                    "weight": 8,
                    "description": "能否提价而不失去客户"
                }
            ]
        },
        {
            "category": "估值安全边际",
            "questions": [
                {
                    "id": "pe_ratio",
                    "question": "市盈率是否合理？",
                    "required": True,
                    "options": ["< 10倍", "10-15倍", "15-25倍", "> 25倍"],
                    "weight": 6,
                    "description": "与历史平均和行业平均比较"
                },
                {
                    "id": "pb_ratio",
                    "question": "市净率是否合理？",
                    "required": True,
                    "options": ["< 1.0", "1.0-1.5", "1.5-3.0", "> 3.0"],
                    "weight": 5,
                    "description": "ROE > 15% 时 PB 可适当提高"
                },
                {
                    "id": "dividend_yield",
                    "question": "股息率是否满意？",
                    "required": False,
                    "options": ["> 5%", "3-5%", "1-3%", "< 1% 或无分红"],
                    "weight": 4,
                    "description": "成熟企业股息率 > 3% 为佳"
                },
                {
                    "id": "margin_of_safety",
                    "question": "安全边际是否充足？",
                    "required": True,
                    "options": ["> 50%", "30-50%", "10-30%", "< 10%"],
                    "weight": 10,
                    "description": "内在价值与市价差异"
                }
            ]
        },
        {
            "category": "长期前景",
            "questions": [
                {
                    "id": "industry_growth",
                    "question": "所在行业是否有增长前景？",
                    "required": True,
                    "options": ["高增长", "稳定增长", "增长放缓", "夕阳行业"],
                    "weight": 6,
                    "description": "行业生命周期和市场空间"
                },
                {
                    "id": "regulatory_risk",
                    "question": "监管风险是否可控？",
                    "required": True,
                    "options": ["低风险", "中等风险", "高风险", "极高风险"],
                    "weight": 7,
                    "description": "政策变化、监管要求等"
                },
                {
                    "id": "sustainability",
                    "question": "商业模式是否可持续？",
                    "required": True,
                    "options": ["高度可持续", "基本可持续", "存在挑战", "难以持续"],
                    "weight": 8,
                    "description": "商业模式的长期生命力"
                }
            ]
        }
    ]
}

# 快烟蒂股检查清单 (适用于困境反转)
CIGARETTE_BUTT_CHECKLIST_TEMPLATE = {
    "name": "烟蒂股投资检查清单",
    "description": "专门用于评估低价股和困境反转机会的检查清单",
    "checklist_items": [
        {
            "category": "资产安全",
            "questions": [
                {
                    "id": "net_current_assets",
                    "question": "净流动资产是否 > 市值？",
                    "required": True,
                    "options": ["显著 > 市值", "略 > 市值", "接近市值", "小于市值"],
                    "weight": 10,
                    "description": "净流动资产 = 流动资产 - 总负债"
                },
                {
                    "id": "debt_level",
                    "question": "债务水平是否极低？",
                    "required": True,
                    "options": ["无债务", "债务极少", "低债务", "债务较重"],
                    "weight": 8,
                    "description": "总债务 < 净资产的30%"
                }
            ]
        },
        {
            "category": "盈利能力",
            "questions": [
                {
                    "id": "recent_profitability",
                    "question": "最近是否有盈利记录？",
                    "required": True,
                    "options": ["持续盈利", "偶尔盈利", "盈亏平衡", "持续亏损"],
                    "weight": 6,
                    "description": "过去3-5年的盈利情况"
                }
            ]
        }
    ]
}

def calculate_checklist_score(checklist_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    计算检查清单评分

    Args:
        checklist_data: 用户填写的检查清单数据

    Returns:
        包含总分、各分类得分和建议的结果
    """
    total_score = 0
    total_weight = 0
    category_scores = {}

    # 检查每个类别
    for category in checklist_data.get("categories", []):
        category_name = category.get("name", "")
        category_score = 0
        category_weight = 0

        # 检查每个问题
        for question in category.get("questions", []):
            answer = question.get("answer")
            weight = question.get("weight", 1)

            # 根据答案类型评分
            if answer is not None:
                if question.get("options"):
                    # 选择题评分
                    options = question["options"]
                    if len(options) == 4:
                        # 4个选项：[4,3,2,1] 分
                        score_mapping = {options[0]: 4, options[1]: 3, options[2]: 2, options[3]: 1}
                    elif len(options) == 3:
                        # 3个选项：[3,2,1] 分
                        score_mapping = {options[0]: 3, options[1]: 2, options[2]: 1}
                    else:
                        score_mapping = {options[0]: 4, options[-1]: 1}

                    question_score = score_mapping.get(answer, 1)
                else:
                    # 非选择题：完成得满分
                    question_score = 4 if question.get("completed", False) else 1

                category_score += question_score * weight
                category_weight += weight

        if category_weight > 0:
            final_category_score = (category_score / category_weight) * 25  # 转换为100分制
            category_scores[category_name] = {
                "score": final_category_score,
                "weight": category_weight,
                "completed": category_weight > 0
            }
            total_score += category_score
            total_weight += category_weight

    # 计算总分
    final_total_score = (total_score / total_weight * 25) if total_weight > 0 else 0

    # 生成建议
    recommendations = []
    if final_total_score < 50:
        recommendations.append("⚠️ 检查清单评分较低，建议重新评估投资决策")
    elif final_total_score < 70:
        recommendations.append("⚡ 存在一些风险因素，建议谨慎考虑")
    elif final_total_score < 85:
        recommendations.append("✅ 基本符合投资标准，可以继续研究")
    else:
        recommendations.append("🎯 优秀标的，符合价值投资标准")

    return {
        "total_score": final_total_score,
        "total_weight": total_weight,
        "category_scores": category_scores,
        "recommendations": recommendations,
        "completion_rate": (total_weight / 100) * 100,  # 假设总权重为100
        "evaluated_at": datetime.utcnow()
    }


def validate_checklist_completeness(checklist_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    验证检查清单完整性

    Args:
        checklist_data: 检查清单数据

    Returns:
        验证结果
    """
    required_questions = []
    completed_required = 0
    total_required = 0

    for category in checklist_data.get("categories", []):
        for question in category.get("questions", []):
            if question.get("required", False):
                total_required += 1
                if question.get("answer") is not None:
                    completed_required += 1
                else:
                    required_questions.append({
                        "category": category.get("name", ""),
                        "question": question.get("question", ""),
                        "id": question.get("id", "")
                    })

    completion_rate = (completed_required / total_required * 100) if total_required > 0 else 100

    return {
        "is_complete": completion_rate == 100,
        "completion_rate": completion_rate,
        "completed_required": completed_required,
        "total_required": total_required,
        "missing_questions": required_questions
    }


if __name__ == "__main__":
    # 测试检查清单评分
    print("🔍 测试检查清单评分系统")

    # 示例检查清单数据
    test_checklist = {
        "categories": [
            {
                "name": "管理层评估",
                "questions": [
                    {
                        "id": "management_honesty",
                        "question": "管理层是否诚信透明？",
                        "answer": "是",
                        "weight": 10,
                        "options": ["是", "否", "不确定"],
                        "completed": True
                    },
                    {
                        "id": "management_capability",
                        "question": "管理层是否有足够的专业能力？",
                        "answer": "良好",
                        "weight": 8,
                        "options": ["优秀", "良好", "一般", "较差"],
                        "completed": True
                    }
                ]
            }
        ]
    }

    result = calculate_checklist_score(test_checklist)
    print(f"✅ 检查清单评分: {result['total_score']:.1f}/100")
    print(f"   建议: {result['recommendations'][0]}")
    print(f"   完成率: {result['completion_rate']:.1f}%")

    # 验证完整性
    validation = validate_checklist_completeness(test_checklist)
    print(f"   完整性: {'✅' if validation['is_complete'] else '❌'} ({validation['completion_rate']:.1f}%)")