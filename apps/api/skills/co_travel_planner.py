# -*- coding: utf-8 -*-
"""
人宠同行行程规划 Skill
"""
import json
from typing import Dict, List, Optional, Any
import sys
import os
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one
from config import settings
from openai import OpenAI

# 延迟初始化 Qwen 客户端
_client = None

def get_client():
    global _client
    if _client is None and settings.dashscope_api_key:
        _client = OpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url
        )
    return _client

# MCP 兼容的工具定义
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_itinerary",
            "description": "根据时间和意图生成人宠同行行程规划，返回包含时间、活动、POI、费用的完整时间轴",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {"type": "string", "description": "开始时间，如 14:00"},
                    "end_time": {"type": "string", "description": "结束时间，如 18:00"},
                    "location": {"type": "string", "description": "地点区域，如 望京"},
                    "pet_name": {"type": "string", "description": "宠物名字"},
                    "intent": {"type": "string", "description": "用户意图，如 遛狗+吃饭"}
                },
                "required": ["start_time", "end_time", "location", "pet_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "optimize_route",
            "description": "优化多个POI之间的路线，选择步行或打车",
            "parameters": {
                "type": "object",
                "properties": {
                    "poi_ids": {"type": "array", "items": {"type": "string"}, "description": "POI ID 列表"},
                    "pet_constraints": {"type": "object", "description": "宠物约束，如体重、笼具需求"}
                },
                "required": ["poi_ids"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_pet_taxi",
            "description": "预约宠物友好打车服务",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "出发地地址"},
                    "destination": {"type": "string", "description": "目的地地址"},
                    "pet_name": {"type": "string", "description": "宠物名字"},
                    "time": {"type": "string", "description": "出发时间"}
                },
                "required": ["origin", "destination", "pet_name"]
            }
        }
    }
]


def generate_itinerary(start_time: str, end_time: str, location: str, pet_name: str, intent: str = "") -> Dict[str, Any]:
    """生成行程规划"""
    
    # 1. 获取宠物信息
    pet = execute_one(
        "SELECT * FROM pets WHERE name LIKE ?",
        (f"%{pet_name}%",)
    )
    
    if not pet:
        return {"error": f"未找到宠物: {pet_name}"}
    
    # 2. 搜索附近的宠物友好 POI
    pois = execute_query(
        """SELECT * FROM pois 
           WHERE location LIKE ? 
           AND category IN ('restaurant', 'cafe', 'park', 'mall')
           ORDER BY rating DESC
           LIMIT 10""",
        (f'%{location}%',)
    )
    
    if not pois:
        return {"error": f"未找到 {location} 附近的宠物友好地点"}
    
    # 3. 根据宠物体重过滤 POI
    pet_weight = pet.get("weight_kg") or 0
    filtered_pois = []
    for poi in pois:
        size_limit = poi.get("size_limit_kg")
        if size_limit is None or pet_weight <= size_limit or pet_weight == 0:
            filtered_pois.append(poi)
    
    if not filtered_pois:
        filtered_pois = pois[:3]  # 如果都被过滤了，取前3个
    
    # 4. 尝试使用 Qwen 生成行程，如果失败则返回简化版本
    client = get_client()
    
    if client:
        poi_list = "\n".join([
            f"- {p['name']} ({p['category']}): {p.get('user_reviews_excerpt', '宠物友好')}"
            for p in filtered_pois[:5]
        ])
        
        prompt = f"""你是一个宠物出行规划专家。请根据以下信息生成一个详细的人宠同行行程。

宠物信息：
- 名字: {pet['name']}
- 品种: {pet['breed']}
- 体重: {pet.get('weight_kg', '未知')}kg
- 性格: {pet.get('temperament', '未知')}

时间: {start_time} - {end_time}
地点: {location}
用户意图: {intent or '带宠物出去玩'}

可选择的宠物友好地点:
{poi_list}

请生成一个 JSON 格式的行程安排，包含 3-4 个活动：
{{
  "timeline": [
    {{
      "time": "14:00",
      "duration_minutes": 60,
      "activity": "活动名称",
      "poi_name": "地点名称",
      "poi_id": "POI的ID",
      "pet_note": "宠物贴心提示",
      "cost": 100
    }}
  ],
  "total_cost": 300,
  "total_duration_minutes": 240,
  "transportation": "建议交通方式"
}}

注意：
1. 时间要连续，不要有空隙
2. 户外活动后要安排休息
3. 体重>{pet_weight}kg的宠物{f"需要考虑交通限制" if pet_weight > 10 else "活动范围较灵活"}
4. 费用要合理估算
5. pet_note 要给出具体的宠物照顾建议

只输出JSON，不要有其他文字。"""

        try:
            response = client.chat.completions.create(
                model=settings.qwen_model,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 移除可能的 markdown 代码块标记
            if result_text.startswith("```"):
                lines = result_text.split("\n")
                result_text = "\n".join(lines[1:-1])
            
            itinerary = json.loads(result_text)
            
            # 补充 POI ID 映射
            poi_map = {p['name']: p['id'] for p in filtered_pois}
            for item in itinerary.get('timeline', []):
                poi_name = item.get('poi_name')
                if poi_name in poi_map:
                    item['poi_id'] = poi_map[poi_name]
            
            return itinerary
            
        except Exception as e:
            print(f"[Warning] AI 生成行程失败，使用简化版本: {e}", file=sys.stderr)
    
    # 返回简化版行程
    return {
        "timeline": [
            {
                "time": start_time,
                "duration_minutes": 60,
                "activity": "户外活动",
                "poi_name": filtered_pois[0]['name'] if filtered_pois else "附近公园",
                "poi_id": filtered_pois[0]['id'] if filtered_pois else None,
                "pet_note": f"注意{pet['name']}的活动量，及时补水",
                "cost": 0
            },
            {
                "time": "待定",
                "duration_minutes": 90,
                "activity": "用餐休息",
                "poi_name": filtered_pois[1]['name'] if len(filtered_pois) > 1 else "附近餐厅",
                "poi_id": filtered_pois[1]['id'] if len(filtered_pois) > 1 else None,
                "pet_note": "选择外摆区，给宠物准备饮水",
                "cost": 150
            }
        ],
        "total_cost": 150,
        "total_duration_minutes": 150,
        "transportation": "建议步行或打车",
        "note": "简化版行程" if not client else "AI 生成失败，使用简化版本"
    }


def optimize_route(poi_ids: List[str], pet_constraints: Dict = None) -> Dict[str, Any]:
    """优化路线"""
    
    if not poi_ids:
        return {"error": "POI 列表为空"}
    
    # 获取 POI 信息
    pois = execute_query(
        "SELECT * FROM pois WHERE id IN ({})".format(
            ",".join(["?" for _ in poi_ids])
        ),
        tuple(poi_ids)
    )
    
    if not pois:
        return {"error": "未找到指定的 POI"}
    
    # 简化的路线优化逻辑
    segments = []
    for i in range(len(pois) - 1):
        from_poi = pois[i]
        to_poi = pois[i + 1]
        
        distance = random.uniform(0.5, 3.0)
        duration = int(distance * 10)
        mode = "步行" if distance < 1.5 else "打车"
        fare = 0 if mode == "步行" else int(distance * 3 + 10)
        
        segments.append({
            "from": from_poi['name'],
            "to": to_poi['name'],
            "mode": mode,
            "distance_km": round(distance, 2),
            "duration_minutes": duration,
            "fare": fare
        })
    
    return {
        "segments": segments,
        "total_distance_km": round(sum(s['distance_km'] for s in segments), 2),
        "total_duration_minutes": sum(s['duration_minutes'] for s in segments),
        "total_fare": sum(s['fare'] for s in segments)
    }


def book_pet_taxi(origin: str, destination: str, pet_name: str, time: str = None) -> Dict[str, Any]:
    """预约宠物打车"""
    
    pet = execute_one(
        "SELECT * FROM pets WHERE name LIKE ?",
        (f"%{pet_name}%",)
    )
    
    if not pet:
        return {"error": f"未找到宠物: {pet_name}"}
    
    pet_weight = pet.get("weight_kg") or 0
    
    if pet_weight > 20:
        car_type = "中型SUV"
        cage_required = True
        extra_fee = 20
    elif pet_weight > 10:
        car_type = "舒适型"
        cage_required = True
        extra_fee = 10
    else:
        car_type = "经济型"
        cage_required = False
        extra_fee = 0
    
    order_id = f"taxi_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    base_fare = random.randint(20, 50)
    total_fare = base_fare + extra_fee
    
    return {
        "order_id": order_id,
        "status": "pending",
        "car_type": car_type,
        "cage_required": cage_required,
        "origin": origin,
        "destination": destination,
        "departure_time": time or "尽快",
        "pet_name": pet['name'],
        "estimated_fare": total_fare,
        "driver_info": {
            "name": "待分配",
            "phone": "待分配",
            "rating": 4.8,
            "accepts_pets": True
        },
        "note": "订单已创建，等待司机接单"
    }


IMPL = {
    "generate_itinerary": generate_itinerary,
    "optimize_route": optimize_route,
    "book_pet_taxi": book_pet_taxi
}
