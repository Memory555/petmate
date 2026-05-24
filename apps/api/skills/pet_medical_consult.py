# -*- coding: utf-8 -*-
"""
宠物医疗咨询 Skill - v2.1 扩充版
"""
import json
from typing import Dict, List, Optional, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "ai_triage",
            "description": "AI 宠物病情初步分诊",
            "parameters": {
                "type": "object",
                "properties": {
                    "pet_name": {"type": "string", "description": "宠物名"},
                    "symptoms": {"type": "string", "description": "症状描述"},
                    "duration": {"type": "string", "description": "持续时间"}
                },
                "required": ["symptoms"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_consultation",
            "description": "预约宠物医院在线咨询",
            "parameters": {
                "type": "object",
                "properties": {
                    "pet_name": {"type": "string", "description": "宠物名"},
                    "hospital_id": {"type": "string", "description": "医院ID"},
                    "symptoms": {"type": "string", "description": "症状描述"}
                },
                "required": ["pet_name", "symptoms"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "emergency_hospital",
            "description": "查找附近宠物急诊医院",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "当前位置"}
                },
                "required": ["location"]
            }
        }
    }
]

# 模拟医院数据（3→8家）
MOCK_HOSPITALS = [
    {"id": "vet_001", "name": "美联众合动物医院(望京店)", "address": "望京", "is_24h": True, "phone": "010-82345678", "specialties": ["急诊", "内科", "外科"], "rating": 4.7, "price_level": 2},
    {"id": "vet_002", "name": "瑞鹏宠物医院(三里屯店)", "address": "三里屯", "is_24h": False, "phone": "010-67890123", "specialties": ["内科", "皮肤科"], "rating": 4.6, "price_level": 2},
    {"id": "vet_003", "name": "芭比堂动物医院(中关村店)", "address": "中关村", "is_24h": True, "phone": "010-56789012", "specialties": ["急诊", "骨科", "眼科"], "rating": 4.8, "price_level": 2},
    {"id": "vet_004", "name": "宠爱国际动物医院(朝阳店)", "address": "朝阳", "is_24h": False, "phone": "010-45678901", "specialties": ["外科", "牙科"], "rating": 4.5, "price_level": 3},
    {"id": "vet_005", "name": "北京农学院动物医院", "address": "回龙观", "is_24h": False, "phone": "010-34567890", "specialties": ["疑难杂症", "内科", "影像科"], "rating": 4.7, "price_level": 1},
    {"id": "vet_006", "name": "安安宠医(国贸店)", "address": "国贸", "is_24h": False, "phone": "010-23456789", "specialties": ["疫苗", "体检", "基础诊疗"], "rating": 4.4, "price_level": 2},
    {"id": "vet_007", "name": "纳吉亚动物医院(望京店)", "address": "望京", "is_24h": True, "phone": "010-12345670", "specialties": ["急诊", "猫科专科"], "rating": 4.6, "price_level": 2},
    {"id": "vet_008", "name": "宠福鑫动物医院(丰台店)", "address": "丰台", "is_24h": False, "phone": "010-98765432", "specialties": ["日常诊疗", "疫苗", "驱虫"], "rating": 4.3, "price_level": 1},
]

def ai_triage(symptoms: str, pet_name: str = "宠物", duration: str = "未知") -> Dict[str, Any]:
    """AI 分诊"""
    # 简单的症状分析
    urgent_keywords = ["呕吐", "抽搐", "不进食", "呼吸困难", "流血", "昏迷", "不吃东西", "不喝水"]
    moderate_keywords = ["拉稀", "咳嗽", "发烧", "食欲下降", "精神不好", "打喷嚏", "皮肤红肿"]
    
    urgency = "low"
    advice = "建议观察，如症状持续可咨询医生"
    possible_conditions = ["轻微不适", "环境变化引起"]
    
    for kw in urgent_keywords:
        if kw in symptoms:
            urgency = "high"
            advice = "⚠️ 建议立即就医！请尽快前往24小时急诊医院。"
            possible_conditions = ["需立即检查，可能为急性肠胃炎、中毒或其他急症"]
            break
    
    if urgency == "low":
        for kw in moderate_keywords:
            if kw in symptoms:
                urgency = "medium"
                advice = "建议尽快预约医生咨询，持续观察症状变化。"
                possible_conditions = ["肠胃炎", "感冒", "过敏", "皮肤感染"]
                break
    
    # 根据紧急程度推荐医院
    if urgency == "high":
        recommended = [h for h in MOCK_HOSPITALS if h["is_24h"]][:3]
    else:
        recommended = MOCK_HOSPITALS[:3]
    
    return {
        "pet_name": pet_name,
        "symptoms": symptoms,
        "duration": duration,
        "urgency": urgency,
        "urgency_label": {"high": "紧急", "medium": "较急", "low": "一般"}[urgency],
        "advice": advice,
        "possible_conditions": possible_conditions,
        "recommended_hospitals": [{"id": h["id"], "name": h["name"], "is_24h": h["is_24h"]} for h in recommended]
    }

def book_consultation(pet_name: str, symptoms: str, hospital_id: str = None) -> Dict[str, Any]:
    """预约咨询"""
    hospital = next((h for h in MOCK_HOSPITALS if h["id"] == hospital_id), MOCK_HOSPITALS[0])
    
    return {
        "consultation_id": f"consult_{os.urandom(4).hex()}",
        "pet_name": pet_name,
        "hospital_name": hospital["name"],
        "hospital_phone": hospital["phone"],
        "symptoms": symptoms,
        "status": "pending",
        "message": f"已为{pet_name}预约{hospital['name']}的在线咨询，请等待医生回复"
    }

def emergency_hospital(location: str) -> List[Dict[str, Any]]:
    """查找急诊医院"""
    results = [h for h in MOCK_HOSPITALS if h["is_24h"]]
    # 按位置简单匹配
    if location:
        location_matched = [h for h in results if location in h["address"]]
        if location_matched:
            return location_matched + [h for h in results if h not in location_matched]
    return sorted(results, key=lambda x: x.get("rating", 0), reverse=True)

IMPL = {
    "ai_triage": ai_triage,
    "book_consultation": book_consultation,
    "emergency_hospital": emergency_hospital
}
