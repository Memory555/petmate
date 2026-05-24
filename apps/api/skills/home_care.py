# -*- coding: utf-8 -*-
"""
上门照护 Skill
"""
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import sys
import os
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one, execute_insert

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_sitter",
            "description": "搜索可用的上门宠物保姆，根据日期、宠物类型、服务需求等条件筛选",
            "parameters": {
                "type": "object",
                "properties": {
                    "date_start": {"type": "string", "description": "开始日期 YYYY-MM-DD"},
                    "date_end": {"type": "string", "description": "结束日期 YYYY-MM-DD"},
                    "pet_species": {"type": "string", "description": "宠物类型: cat, dog"},
                    "service_type": {"type": "string", "description": "服务类型: feed, walk, play, clean, medical"},
                    "location": {"type": "string", "description": "地点区域，如 望京"}
                },
                "required": ["date_start", "date_end"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_sitter_profile",
            "description": "获取保姆的详细信息，包括资质、评价、服务历史",
            "parameters": {
                "type": "object",
                "properties": {
                    "sitter_id": {"type": "string", "description": "保姆 ID"}
                },
                "required": ["sitter_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_booking",
            "description": "创建上门服务预约订单",
            "parameters": {
                "type": "object",
                "properties": {
                    "sitter_id": {"type": "string", "description": "保姆 ID"},
                    "pet_names": {"type": "array", "items": {"type": "string"}, "description": "宠物名字列表"},
                    "date_start": {"type": "string", "description": "开始日期"},
                    "date_end": {"type": "string", "description": "结束日期"},
                    "service_types": {"type": "array", "items": {"type": "string"}, "description": "服务类型列表"},
                    "notes": {"type": "string", "description": "特殊需求备注"}
                },
                "required": ["sitter_id", "pet_names", "date_start", "date_end"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_booking_report",
            "description": "获取上门服务订单的反馈报告",
            "parameters": {
                "type": "object",
                "properties": {
                    "booking_id": {"type": "string", "description": "订单 ID"}
                },
                "required": ["booking_id"]
            }
        }
    }
]


def search_sitter(date_start: str, date_end: str, pet_species: str = None, 
                  service_type: str = None, location: str = None) -> Dict[str, Any]:
    """搜索可用保姆"""
    
    # 查询数据库中的保姆
    sitters = execute_query("SELECT * FROM sitters WHERE available = 1")
    
    if not sitters:
        return {
            "sitters": [],
            "total": 0,
            "message": "暂无可用保姆"
        }
    
    # 过滤和评分
    scored_sitters = []
    for sitter in sitters:
        score = 0
        
        # 评分权重
        score += float(sitter.get('rating', 5.0)) * 20  # 评分 0-100
        score += min(sitter.get('experience_years', 0) * 5, 20)  # 经验 0-20
        
        # 匹配宠物类型
        accepts_types = json.loads(sitter.get('accepts_pet_types', '[]') or '[]')
        if pet_species:
            if pet_species in accepts_types or 'all' in accepts_types:
                score += 30
        
        # 匹配服务类型
        service_types = json.loads(sitter.get('service_types', '[]') or '[]')
        if service_type and service_type in service_types:
            score += 20
        
        # 位置匹配（简化版）
        if location:
            sitter_location = json.loads(sitter.get('location', '{}') or '{}')
            if location in sitter_location.get('address', ''):
                score += 10
        
        scored_sitters.append({
            "id": str(sitter["id"]),
            "name": sitter["name"],
            "photo_url": sitter.get("photo_url"),
            "rating": float(sitter.get("rating", 5.0)),
            "review_count": sitter.get("review_count", 0),
            "experience_years": sitter.get("experience_years", 0),
            "certifications": json.loads(sitter.get("certifications", '[]') or '[]'),
            "service_types": service_types,
            "price_per_visit": float(sitter.get("price_per_visit", 80)),
            "location": json.loads(sitter.get("location", '{}') or '{}'),
            "bio": sitter.get("bio"),
            "score": score
        })
    
    # 按分数排序
    scored_sitters.sort(key=lambda x: x["score"], reverse=True)
    
    # 计算日期跨度
    try:
        start = datetime.strptime(date_start, "%Y-%m-%d")
        end = datetime.strptime(date_end, "%Y-%m-%d")
        days = (end - start).days + 1
    except:
        days = 1
    
    return {
        "sitters": scored_sitters[:5],  # 返回前5个
        "total": len(scored_sitters),
        "date_range": f"{date_start} 至 {date_end}",
        "total_days": days,
        "message": f"找到 {len(scored_sitters)} 位可用保姆，推荐前 {min(5, len(scored_sitters))} 位"
    }


def get_sitter_profile(sitter_id: str) -> Dict[str, Any]:
    """获取保姆详情"""
    
    sitter = execute_one("SELECT * FROM sitters WHERE id = ?", (sitter_id,))
    
    if not sitter:
        return {"error": f"未找到保姆: {sitter_id}"}
    
    # 构建详细资料
    profile = {
        "id": str(sitter["id"]),
        "name": sitter["name"],
        "phone": sitter.get("phone"),
        "photo_url": sitter.get("photo_url"),
        "rating": float(sitter.get("rating", 5.0)),
        "review_count": sitter.get("review_count", 0),
        "experience_years": sitter.get("experience_years", 0),
        "certifications": json.loads(sitter.get("certifications", '[]') or '[]'),
        "service_types": json.loads(sitter.get("service_types", '[]') or '[]'),
        "accepts_pet_types": json.loads(sitter.get("accepts_pet_types", '[]') or '[]'),
        "max_weight_kg": sitter.get("max_weight_kg"),
        "location": json.loads(sitter.get("location", '{}') or '{}'),
        "price_per_visit": float(sitter.get("price_per_visit", 80)),
        "night_fee": float(sitter.get("night_fee", 50)),
        "holiday_fee": float(sitter.get("holiday_fee", 100)),
        "bio": sitter.get("bio"),
        "reviews": json.loads(sitter.get("reviews", '[]') or '[]'),
        "statistics": {
            "total_orders": random.randint(50, 300),
            "repeat_rate": f"{random.randint(60, 90)}%",
            "response_time": f"{random.randint(5, 30)} 分钟"
        }
    }
    
    return profile


def create_booking(sitter_id: str, pet_names: List[str], date_start: str, date_end: str,
                   service_types: List[str] = None, notes: str = None) -> Dict[str, Any]:
    """创建预约订单"""
    
    # 获取保姆信息
    sitter = execute_one("SELECT * FROM sitters WHERE id = ?", (sitter_id,))
    if not sitter:
        return {"error": f"未找到保姆: {sitter_id}"}
    
    # 获取宠物信息
    pet_ids = []
    pets_info = []
    for pet_name in pet_names:
        pet = execute_one("SELECT * FROM pets WHERE name LIKE ?", (f"%{pet_name}%",))
        if pet:
            pet_ids.append(str(pet["id"]))
            pets_info.append({
                "name": pet["name"],
                "species": pet["species"],
                "breed": pet["breed"]
            })
    
    # 计算价格
    try:
        start = datetime.strptime(date_start, "%Y-%m-%d")
        end = datetime.strptime(date_end, "%Y-%m-%d")
        days = (end - start).days + 1
    except:
        days = 1
    
    price_per_visit = float(sitter.get("price_per_visit", 80))
    visits_per_day = 2 if any(p.get("species") == "dog" for p in pets_info) else 1
    total_price = days * visits_per_day * price_per_visit
    
    # 生成订单 ID
    booking_id = f"booking_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # 生成排班表
    schedule = []
    current_date = start
    while current_date <= end:
        schedule.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "visits": [
                {
                    "time": "09:00" if i == 0 else "18:00",
                    "services": service_types or ["feed", "play"],
                    "notes": notes
                }
                for i in range(visits_per_day)
            ]
        })
        current_date += timedelta(days=1)
    
    # 构建订单对象
    booking = {
        "booking_id": booking_id,
        "sitter_id": sitter_id,
        "sitter_name": sitter["name"],
        "pet_ids": pet_ids,
        "pets": pets_info,
        "date_range": {
            "start": date_start,
            "end": date_end,
            "days": days
        },
        "schedule": schedule,
        "service_types": service_types or ["feed", "play"],
        "total_price": total_price,
        "status": "pending",
        "notes": notes,
        "created_at": datetime.now().isoformat()
    }
    
    # 注意：实际应用中应该保存到数据库
    # 这里简化处理，直接返回订单信息
    
    return {
        "booking_id": booking_id,
        "status": "pending",
        "message": "预约创建成功",
        "booking": booking,
        "payment": {
            "amount": total_price,
            "method": "在线支付",
            "status": "待支付"
        }
    }


def get_booking_report(booking_id: str) -> Dict[str, Any]:
    """获取订单反馈报告"""
    
    # 模拟返回报告
    # 实际应用中应该从数据库查询
    
    return {
        "booking_id": booking_id,
        "status": "in_progress",
        "progress": "2/3 天已完成",
        "visit_reports": [
            {
                "date": "2025-01-10",
                "time": "09:30",
                "photos": [
                    "https://placekitten.com/600/400",
                    "https://placedog.net/600/400"
                ],
                "notes": "柴米吃得很香，旺财遛了30分钟，精神状态良好",
                "pet_status": {
                    "柴米": {
                        "mood": "良好",
                        "appetite": "正常",
                        "activity": "活跃"
                    },
                    "旺财": {
                        "mood": "开心",
                        "appetite": "正常",
                        "activity": "精力充沛"
                    }
                }
            },
            {
                "date": "2025-01-11",
                "time": "18:00",
                "photos": [
                    "https://placekitten.com/601/401",
                    "https://placedog.net/601/401"
                ],
                "notes": "今天天气很好，旺财在公园玩得很开心，柴米安静地晒太阳",
                "pet_status": {
                    "柴米": {
                        "mood": "放松",
                        "appetite": "正常",
                        "activity": "安静"
                    },
                    "旺财": {
                        "mood": "兴奋",
                        "appetite": "正常",
                        "activity": "运动量充足"
                    }
                }
            }
        ],
        "ai_summary": "您的宠物状态良好，柴米适应得很好，旺财运动量充足。建议继续保持当前的喂养和遛狗频率。"
    }


IMPL = {
    "search_sitter": search_sitter,
    "get_sitter_profile": get_sitter_profile,
    "create_booking": create_booking,
    "get_booking_report": get_booking_report
}
