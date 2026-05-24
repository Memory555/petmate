# -*- coding: utf-8 -*-
"""
宠物美容预约 Skill - v2.1 扩充版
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
            "name": "search_grooming",
            "description": "搜索附近宠物美容店",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "位置"},
                    "service_type": {"type": "string", "description": "服务类型: bath, grooming, spa"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_grooming",
            "description": "预约宠物美容服务",
            "parameters": {
                "type": "object",
                "properties": {
                    "store_id": {"type": "string", "description": "店铺ID"},
                    "pet_name": {"type": "string", "description": "宠物名"},
                    "service_type": {"type": "string", "description": "服务类型"},
                    "date": {"type": "string", "description": "预约日期"},
                    "time": {"type": "string", "description": "预约时间"}
                },
                "required": ["store_id", "pet_name", "date"]
            }
        }
    }
]

# 模拟美容店数据（3→7家）
MOCK_STORES = [
    {"id": "groom_001", "name": "萌宠美容坊(望京店)", "rating": 4.8, "address": "望京西路", "price_range": "80-200", "services": ["洗澡", "美容造型", "修甲", "除虫"], "accepts": ["cat", "dog"], "phone": "010-88881001"},
    {"id": "groom_002", "name": "爱宠造型工作室(三里屯店)", "rating": 4.6, "address": "三里屯路", "price_range": "100-300", "services": ["洗澡", "创意造型", "SPA", "染色"], "accepts": ["dog"], "phone": "010-88881002"},
    {"id": "groom_003", "name": "专业宠物SPA馆(国贸店)", "rating": 4.9, "address": "国贸", "price_range": "150-500", "services": ["SPA护理", "药浴", "美容", "足部护理"], "accepts": ["cat", "dog"], "phone": "010-88881003"},
    {"id": "groom_004", "name": "小确幸宠物美容(中关村店)", "rating": 4.5, "address": "中关村", "price_range": "60-150", "services": ["洗澡", "基础美容", "修甲"], "accepts": ["cat", "dog", "small"], "phone": "010-88881004"},
    {"id": "groom_005", "name": "喵星人专属美容馆(望京店)", "rating": 4.7, "address": "望京", "price_range": "100-250", "services": ["猫咪洗澡", "猫咪美容", "去毛球", "耳部清洁"], "accepts": ["cat"], "phone": "010-88881005"},
    {"id": "groom_006", "name": "汪星人造型中心(朝阳公园店)", "rating": 4.6, "address": "朝阳公园", "price_range": "80-280", "services": ["洗澡", "造型", "手剪", "药浴"], "accepts": ["dog"], "phone": "010-88881006"},
    {"id": "groom_007", "name": "宠爱有家美容店(丰台店)", "rating": 4.4, "address": "丰台", "price_range": "50-120", "services": ["洗澡", "基础美容"], "accepts": ["cat", "dog"], "phone": "010-88881007"},
]

def search_grooming(location: str, service_type: str = "bath") -> List[Dict[str, Any]]:
    """搜索美容店"""
    results = []
    for store in MOCK_STORES:
        if location.lower() in store["address"].lower() or location in store["name"]:
            results.append(store)
    
    if not results:
        results = MOCK_STORES  # 返回所有店铺
    
    return sorted(results, key=lambda x: x["rating"], reverse=True)

def book_grooming(store_id: str, pet_name: str, date: str, time: str = "10:00", service_type: str = "bath") -> Dict[str, Any]:
    """预约美容服务"""
    store = next((s for s in MOCK_STORES if s["id"] == store_id), MOCK_STORES[0])
    
    service_names = {"bath": "洗澡", "grooming": "美容造型", "spa": "SPA护理"}
    
    return {
        "booking_id": f"groom_{os.urandom(4).hex()}",
        "store_name": store["name"],
        "pet_name": pet_name,
        "service": service_names.get(service_type, "洗澡"),
        "date": date,
        "time": time,
        "status": "confirmed",
        "message": f"已为{pet_name}预约{store['name']}的{service_names.get(service_type, '洗澡')}服务，时间：{date} {time}"
    }

IMPL = {
    "search_grooming": search_grooming,
    "book_grooming": book_grooming
}
