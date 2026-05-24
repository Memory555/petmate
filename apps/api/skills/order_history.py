# -*- coding: utf-8 -*-
"""
订单历史与评价 Skill - 支持查看历史订单、评价服务
"""
import json
import os
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one, execute_insert

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_history",
            "description": "查询用户的历史订单记录，包括上门照护、打车、用品订单等",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "用户ID"},
                    "order_type": {"type": "string", "description": "订单类型筛选: home_care, taxi, supplies, grooming, medical"},
                    "status": {"type": "string", "description": "状态筛选: pending, in_progress, completed, cancelled"},
                    "limit": {"type": "integer", "description": "返回数量限制，默认10"}
                },
                "required": ["user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rate_service",
            "description": "对已完成的服务订单进行评价",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "订单ID"},
                    "rating": {"type": "number", "description": "评分 1-5"},
                    "comment": {"type": "string", "description": "评价内容"},
                    "order_type": {"type": "string", "description": "订单类型: home_care, taxi, grooming"}
                },
                "required": ["order_id", "rating"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_pet_reminders",
            "description": "检查宠物的提醒事项，包括疫苗到期、驱虫到期、库存不足等",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "用户ID"}
                },
                "required": ["user_id"]
            }
        }
    }
]

# 订单类型名称映射
ORDER_TYPE_NAMES = {
    "home_care": "上门照护",
    "taxi": "宠物打车",
    "supplies": "用品订单",
    "grooming": "美容服务",
    "medical": "医疗咨询"
}

# 模拟历史订单数据（用于演示，12条覆盖多用户多类型）
MOCK_ORDERS = [
    # ── 用户1（小明）的订单：7条 ──
    {
        "id": "booking_20260510001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "home_care",
        "order_type_name": "上门照护",
        "sitter_name": "王阿姨",
        "pet_names": ["柴米", "旺财"],
        "date_range": {"start": "2026-05-08", "end": "2026-05-10"},
        "total_price": 480,
        "status": "completed",
        "rating": 5,
        "comment": "王阿姨很细心，柴米和旺财都很喜欢她",
        "created_at": "2026-05-07T10:30:00"
    },
    {
        "id": "taxi_20260505001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "taxi",
        "order_type_name": "宠物打车",
        "route": "望京 → 三里屯",
        "pet_name": "旺财",
        "total_price": 35,
        "status": "completed",
        "rating": 4,
        "comment": "司机很友善，车内干净",
        "created_at": "2026-05-05T14:00:00"
    },
    {
        "id": "groom_20260503001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "grooming",
        "order_type_name": "美容服务",
        "store_name": "萌宠美容坊(望京店)",
        "pet_name": "柴米",
        "service": "洗澡+美容",
        "total_price": 150,
        "status": "completed",
        "rating": None,
        "comment": None,
        "created_at": "2026-05-03T11:00:00"
    },
    {
        "id": "supplies_20260501001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "supplies",
        "order_type_name": "用品订单",
        "items": "皇家猫粮 2kg × 2, 豆腐猫砂 6L",
        "total_price": 301,
        "status": "completed",
        "rating": 5,
        "created_at": "2026-05-01T09:00:00"
    },
    {
        "id": "booking_20260425001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "home_care",
        "order_type_name": "上门照护",
        "sitter_name": "刘姐",
        "pet_names": ["柴米"],
        "date_range": {"start": "2026-04-22", "end": "2026-04-25"},
        "total_price": 720,
        "status": "completed",
        "rating": 5,
        "comment": "刘姐非常专业，还帮我喂了药",
        "created_at": "2026-04-21T16:00:00"
    },
    {
        "id": "taxi_20260420001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "taxi",
        "order_type_name": "宠物打车",
        "route": "望京 → 朝阳公园",
        "pet_name": "旺财",
        "total_price": 28,
        "status": "completed",
        "rating": 5,
        "comment": "吴师傅的SUV很宽敞，旺财坐得很舒服",
        "created_at": "2026-04-20T09:00:00"
    },
    {
        "id": "medical_20260415001",
        "user_id": "00000000-0000-0000-0000-000000000001",
        "order_type": "medical",
        "order_type_name": "医疗咨询",
        "hospital_name": "美联众合动物医院(望京店)",
        "pet_name": "柴米",
        "symptoms": "轻微呕吐",
        "total_price": 120,
        "status": "completed",
        "rating": 4,
        "comment": "医生很专业，给出了饮食调整建议",
        "created_at": "2026-04-15T15:30:00"
    },
    # ── 用户2（张三）的订单：3条 ──
    {
        "id": "booking_20260508001",
        "user_id": "00000000-0000-0000-0000-000000000002",
        "order_type": "home_care",
        "order_type_name": "上门照护",
        "sitter_name": "赵阿姨",
        "pet_names": ["小白", "大黄"],
        "date_range": {"start": "2026-05-06", "end": "2026-05-08"},
        "total_price": 540,
        "status": "completed",
        "rating": 5,
        "comment": "赵阿姨顺便帮大黄剪了毛，太贴心了",
        "created_at": "2026-05-05T18:00:00"
    },
    {
        "id": "groom_20260428001",
        "user_id": "00000000-0000-0000-0000-000000000002",
        "order_type": "grooming",
        "order_type_name": "美容服务",
        "store_name": "小确幸宠物美容(中关村店)",
        "pet_name": "大黄",
        "service": "洗澡+修甲",
        "total_price": 100,
        "status": "completed",
        "rating": 4,
        "created_at": "2026-04-28T10:00:00"
    },
    {
        "id": "supplies_20260420001",
        "user_id": "00000000-0000-0000-0000-000000000002",
        "order_type": "supplies",
        "order_type_name": "用品订单",
        "items": "渴望狗粮 5kg, 磨牙骨 × 2",
        "total_price": 414,
        "status": "completed",
        "rating": 5,
        "created_at": "2026-04-20T11:00:00"
    },
    # ── 用户3（李四）的订单：2条 ──
    {
        "id": "taxi_20260512001",
        "user_id": "00000000-0000-0000-0000-000000000003",
        "order_type": "taxi",
        "order_type_name": "宠物打车",
        "route": "三里屯 → 朝阳公园",
        "pet_name": "豆豆",
        "total_price": 22,
        "status": "completed",
        "rating": 5,
        "created_at": "2026-05-12T16:00:00"
    },
    {
        "id": "medical_20260509001",
        "user_id": "00000000-0000-0000-0000-000000000003",
        "order_type": "medical",
        "order_type_name": "医疗咨询",
        "hospital_name": "瑞鹏宠物医院(三里屯店)",
        "pet_name": "皮皮",
        "symptoms": "拆家、精力过旺",
        "total_price": 80,
        "status": "completed",
        "rating": 3,
        "comment": "建议多运动，但方案不够具体",
        "created_at": "2026-05-09T14:00:00"
    },
]


def get_order_history(user_id: str, order_type: str = None, status: str = None, 
                      limit: int = 10) -> Dict[str, Any]:
    """查询用户历史订单"""
    
    # 尝试从数据库查询
    try:
        bookings = execute_query(
            "SELECT * FROM home_care_bookings WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
        if bookings:
            orders = []
            for b in bookings:
                orders.append({
                    "id": str(b["id"]),
                    "order_type": "home_care",
                    "order_type_name": "上门照护",
                    "date": str(b.get("date_range_start", "")),
                    "status": b.get("status", "completed"),
                    "total_price": b.get("total_price"),
                    "created_at": str(b.get("created_at", ""))
                })
            return {"orders": orders, "total": len(orders)}
    except Exception as e:
        print(f"[Warning] DB query failed: {e}", file=sys.stderr)
    
    # 使用模拟数据
    filtered = [o for o in MOCK_ORDERS if o["user_id"] == user_id]
    
    if order_type:
        filtered = [o for o in filtered if o["order_type"] == order_type]
    if status:
        filtered = [o for o in filtered if o["status"] == status]
    
    # 排序（最新在前）
    filtered.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {
        "orders": filtered[:limit],
        "total": len(filtered),
        "message": f"找到 {len(filtered)} 条历史订单"
    }


def rate_service(order_id: str, rating: float, comment: str = None, 
                 order_type: str = "home_care") -> Dict[str, Any]:
    """评价服务"""
    
    if rating < 1 or rating > 5:
        return {"error": "评分必须在 1-5 之间"}
    
    # 查找订单
    order = next((o for o in MOCK_ORDERS if o["id"] == order_id), None)
    
    if not order:
        # 即使找不到也返回成功（模拟）
        return {
            "order_id": order_id,
            "rating": rating,
            "comment": comment,
            "status": "rated",
            "message": f"评价成功！感谢您的 {rating} 星评价" + (f"：{comment}" if comment else "")
        }
    
    # 更新模拟数据
    order["rating"] = rating
    if comment:
        order["comment"] = comment
    
    return {
        "order_id": order_id,
        "order_type_name": order.get("order_type_name", "服务"),
        "rating": rating,
        "comment": comment,
        "status": "rated",
        "message": f"已为「{order.get('order_type_name', '服务')}」提交 {rating} 星评价" + (f"：{comment}" if comment else "")
    }


def check_pet_reminders(user_id: str) -> Dict[str, Any]:
    """检查宠物提醒事项"""
    
    reminders = []
    today = datetime.now().date()
    
    try:
        pets = execute_query("SELECT * FROM pets WHERE user_id = ?", (user_id,))
        
        for pet in pets:
            pet_name = pet["name"]
            
            # 检查疫苗到期
            vaccine_status = pet.get("vaccine_status", "{}")
            if isinstance(vaccine_status, str):
                try:
                    vaccine_status = json.loads(vaccine_status)
                except:
                    vaccine_status = {}
            
            for vaccine_name, vaccine_date_str in vaccine_status.items():
                try:
                    vaccine_date = datetime.strptime(vaccine_date_str, "%Y-%m-%d").date()
                    days_until = (vaccine_date - today).days
                    
                    # 疫苗已过期或即将到期
                    if days_until < 0:
                        reminders.append({
                            "type": "vaccine",
                            "icon": "💉",
                            "pet_name": pet_name,
                            "text": f"💉 {pet_name}的{vaccine_name}疫苗已过期{abs(days_until)}天，建议尽快补种",
                            "urgent": True
                        })
                    elif days_until <= 30:
                        reminders.append({
                            "type": "vaccine",
                            "icon": "💉",
                            "pet_name": pet_name,
                            "text": f"💉 {pet_name}的{vaccine_name}疫苗还有{days_until}天到期",
                            "urgent": days_until <= 7
                        })
                except:
                    pass
            
            # 检查库存
            try:
                from skills.pet_supplies_order import check_inventory
                inventory = check_inventory(pet_name)
                if inventory.get("inventory_status") == "low":
                    for item in inventory.get("items_needed", []):
                        if item.get("urgency") == "high":
                            reminders.append({
                                "type": "supply",
                                "icon": "🛒",
                                "pet_name": pet_name,
                                "text": f"🛒 {pet_name}的{item['item']}库存不足（剩余{item.get('current', '未知')}），建议补货",
                                "urgent": True
                            })
            except:
                pass
        
    except Exception as e:
        print(f"[Warning] Reminder check failed: {e}", file=sys.stderr)
        # Fallback reminders
        reminders = [
            {"type": "vaccine", "icon": "💉", "pet_name": "柴米", "text": "💉 柴米的狂犬疫苗已过期，建议尽快补种", "urgent": True},
            {"type": "supply", "icon": "🛒", "pet_name": "柴米", "text": "🛒 柴米的猫粮库存较低，建议补货", "urgent": False},
        ]
    
    # 季节性提醒
    month = today.month
    if month >= 6 and month <= 8:
        reminders.append({
            "type": "seasonal", "icon": "☀️", "pet_name": "",
            "text": "☀️ 夏季提醒：注意宠物防暑降温，避免中午外出，保证充足饮水",
            "urgent": False
        })
    elif month >= 12 or month <= 2:
        reminders.append({
            "type": "seasonal", "icon": "❄️", "pet_name": "",
            "text": "❄️ 冬季提醒：注意宠物保暖，短毛品种外出可穿衣服",
            "urgent": False
        })
    
    # 驱虫提醒（假设每3个月一次）
    reminders.append({
        "type": "deworming", "icon": "🐛", "pet_name": "",
        "text": "🐛 提醒：定期驱虫对宠物健康很重要，建议每3个月进行一次体内外驱虫",
        "urgent": False
    })
    
    return {
        "reminders": reminders,
        "total": len(reminders),
        "urgent_count": sum(1 for r in reminders if r.get("urgent")),
        "message": f"共 {len(reminders)} 条提醒，其中 {sum(1 for r in reminders if r.get('urgent'))} 条紧急"
    }


IMPL = {
    "get_order_history": get_order_history,
    "rate_service": rate_service,
    "check_pet_reminders": check_pet_reminders
}
