# -*- coding: utf-8 -*-
"""
宠物友好 POI 推荐 Skill
"""
import json
from typing import Dict, List, Optional, Any
import sys
import os
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_poi",
            "description": "搜索附近的宠物友好地点（餐厅、咖啡厅、公园等）",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "地点区域，如 望京、三里屯"},
                    "category": {"type": "string", "description": "类型: restaurant, cafe, park, mall, hotel, hospital"},
                    "pet_weight": {"type": "number", "description": "宠物体重(kg)，用于筛选可接受的地点"},
                    "radius_km": {"type": "number", "description": "搜索半径(公里)，默认5公里"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_poi_detail",
            "description": "获取 POI 的详细信息，包括宠物政策、设施、评价等",
            "parameters": {
                "type": "object",
                "properties": {
                    "poi_id": {"type": "string", "description": "POI ID"}
                },
                "required": ["poi_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "检查 POI 是否有空位或可预订",
            "parameters": {
                "type": "object",
                "properties": {
                    "poi_id": {"type": "string", "description": "POI ID"},
                    "time": {"type": "string", "description": "预订时间，如 14:00"},
                    "party_size": {"type": "integer", "description": "人数"}
                },
                "required": ["poi_id"]
            }
        }
    }
]


def search_poi(location: str, category: str = None, pet_weight: float = None, 
               radius_km: float = 5.0) -> Dict[str, Any]:
    """搜索宠物友好地点"""
    
    # 构建查询
    query = """SELECT * FROM pois 
               WHERE location LIKE ?"""
    params = [f'%{location}%']
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    query += " ORDER BY rating DESC LIMIT 20"
    
    pois = execute_query(query, tuple(params))
    
    if not pois:
        return {
            "pois": [],
            "total": 0,
            "message": f"未找到 {location} 附近的宠物友好地点"
        }
    
    # 过滤和增强
    filtered_pois = []
    for poi in pois:
        size_limit = poi.get("size_limit_kg")
        
        # 根据宠物体重过滤
        if pet_weight and size_limit and pet_weight > size_limit:
            continue
        
        # 计算距离（模拟）
        distance = random.uniform(0.5, radius_km)
        
        # 构建返回对象
        poi_data = {
            "id": str(poi["id"]),
            "name": poi["name"],
            "category": poi["category"],
            "location": json.loads(poi.get("location", '{}') or '{}'),
            "pet_policy": poi.get("pet_policy"),
            "size_limit_kg": poi.get("size_limit_kg"),
            "requires_cage": bool(poi.get("requires_cage")),
            "has_pet_menu": bool(poi.get("has_pet_menu")),
            "pet_amenities": json.loads(poi.get("pet_amenities", '[]') or '[]'),
            "rating": float(poi.get("rating", 4.0)),
            "price_level": poi.get("price_level"),
            "distance_km": round(distance, 2),
            "user_reviews_excerpt": poi.get("user_reviews_excerpt")
        }
        
        filtered_pois.append(poi_data)
    
    # 按距离排序
    filtered_pois.sort(key=lambda x: x["distance_km"])
    
    # 按类别统计
    category_count = {}
    for poi in filtered_pois:
        cat = poi["category"]
        category_count[cat] = category_count.get(cat, 0) + 1
    
    return {
        "pois": filtered_pois[:10],
        "total": len(filtered_pois),
        "location": location,
        "radius_km": radius_km,
        "category_distribution": category_count,
        "message": f"找到 {len(filtered_pois)} 个宠物友好地点"
    }


def get_poi_detail(poi_id: str) -> Dict[str, Any]:
    """获取 POI 详情"""
    
    poi = execute_one("SELECT * FROM pois WHERE id = ?", (poi_id,))
    
    if not poi:
        return {"error": f"未找到地点: {poi_id}"}
    
    # 构建详细对象
    detail = {
        "id": str(poi["id"]),
        "name": poi["name"],
        "category": poi["category"],
        "location": json.loads(poi.get("location", '{}') or '{}'),
        "pet_policy": {
            "type": poi.get("pet_policy"),
            "description": _get_policy_description(poi.get("pet_policy")),
            "size_limit_kg": poi.get("size_limit_kg"),
            "requires_cage": bool(poi.get("requires_cage"))
        },
        "amenities": {
            "has_pet_menu": bool(poi.get("has_pet_menu")),
            "has_reservation": bool(poi.get("has_reservation")),
            "pet_amenities": json.loads(poi.get("pet_amenities", '[]') or '[]')
        },
        "rating": float(poi.get("rating", 4.0)),
        "price_level": poi.get("price_level"),
        "opening_hours": {
            "weekday": "10:00-22:00",
            "weekend": "09:00-23:00"
        },
        "contact": {
            "phone": "010-12345678",
            "address": json.loads(poi.get("location", '{}') or '{}').get("address", "")
        },
        "reviews": [
            {
                "user": "用户A",
                "rating": 5,
                "content": "带我家柯基去过，服务很好，还提供宠物饮水",
                "date": "2025-01-05"
            },
            {
                "user": "用户B",
                "rating": 4,
                "content": "环境不错，外摆区可以带宠物",
                "date": "2025-01-08"
            }
        ],
        "tips": [
            "建议提前预约",
            "小型犬可以直接入座外摆区",
            "店内提供宠物饮水服务"
        ],
        "user_reviews_excerpt": poi.get("user_reviews_excerpt")
    }
    
    return detail


def check_availability(poi_id: str, time: str = None, party_size: int = 2) -> Dict[str, Any]:
    """检查可用性"""
    
    poi = execute_one("SELECT * FROM pois WHERE id = ?", (poi_id,))
    
    if not poi:
        return {"error": f"未找到地点: {poi_id}"}
    
    # 模拟检查结果
    available = random.random() > 0.2  # 80% 可用
    
    result = {
        "poi_id": poi_id,
        "poi_name": poi["name"],
        "requested_time": time or "尽快",
        "party_size": party_size,
        "available": available
    }
    
    if available:
        result.update({
            "message": "有空位，可以预订",
            "booking_options": [
                {
                    "time": time or "12:00",
                    "available_seats": party_size + random.randint(0, 2)
                },
                {
                    "time": f"{int(time.split(':')[0]) + 1}:00" if time else "13:00",
                    "available_seats": party_size + random.randint(1, 3)
                }
            ]
        })
    else:
        result.update({
            "message": "该时段已满，推荐以下时间段",
            "alternative_times": [
                {
                    "time": "11:00",
                    "available_seats": party_size + 1
                },
                {
                    "time": "14:00",
                    "available_seats": party_size + 2
                },
                {
                    "time": "17:00",
                    "available_seats": party_size + 3
                }
            ]
        })
    
    return result


def _get_policy_description(policy: str) -> str:
    """获取政策描述"""
    policy_map = {
        "free": "宠物可自由进入，无特殊限制",
        "outdoor": "仅允许在户外区域或外摆区",
        "cage_required": "需要携带笼具或宠物推车",
        "no_ground": "宠物不能落地，需抱在怀里或放在推车中"
    }
    return policy_map.get(policy, "请咨询店家了解具体的宠物政策")


IMPL = {
    "search_poi": search_poi,
    "get_poi_detail": get_poi_detail,
    "check_availability": check_availability
}
