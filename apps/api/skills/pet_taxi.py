# -*- coding: utf-8 -*-
"""
宠物打车 Skill - v2.1 扩充版（增加车辆/司机模拟数据）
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
            "name": "estimate_pet_ride",
            "description": "估算宠物打车费用",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "出发地"},
                    "destination": {"type": "string", "description": "目的地"},
                    "pet_weight": {"type": "number", "description": "宠物体重(kg)"}
                },
                "required": ["origin", "destination"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_pet_ride",
            "description": "预约宠物打车",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "出发地"},
                    "destination": {"type": "string", "description": "目的地"},
                    "pet_name": {"type": "string", "description": "宠物名"},
                    "time": {"type": "string", "description": "出发时间"}
                },
                "required": ["origin", "destination"]
            }
        }
    }
]

# 模拟宠物友好车辆/司机数据（8位司机）
MOCK_DRIVERS = [
    {"id": "drv_001", "name": "刘师傅", "car": "丰田卡罗拉", "car_type": "中型车", "plate": "京A·88001", "rating": 4.9, "pet_friendly_years": 3, "max_weight": 15, "features": ["宠物垫", "车载消毒"], "area": "望京"},
    {"id": "drv_002", "name": "赵师傅", "car": "比亚迪秦", "car_type": "中型车", "plate": "京A·88002", "rating": 4.8, "pet_friendly_years": 2, "max_weight": 15, "features": ["宠物笼", "一次性垫子"], "area": "三里屯"},
    {"id": "drv_003", "name": "马师傅", "car": "特斯拉Model Y", "car_type": "中型SUV", "plate": "京A·88003", "rating": 4.9, "pet_friendly_years": 4, "max_weight": 25, "features": ["超大全景天窗", "宠物安全带"], "area": "朝阳"},
    {"id": "drv_004", "name": "陈师傅", "car": "别克GL8", "car_type": "大型MPV", "plate": "京A·88004", "rating": 4.7, "pet_friendly_years": 5, "max_weight": 40, "features": ["宽敞空间", "可放笼具", "空调分区"], "area": "国贸"},
    {"id": "drv_005", "name": "孙师傅", "car": "大众途观", "car_type": "大型SUV", "plate": "京A·88005", "rating": 4.8, "pet_friendly_years": 3, "max_weight": 35, "features": ["后座防水套", "宠物饮水"], "area": "海淀"},
    {"id": "drv_006", "name": "周师傅", "car": "本田飞度", "car_type": "小型车", "plate": "京A·88006", "rating": 4.6, "pet_friendly_years": 1, "max_weight": 8, "features": ["猫咪专用箱"], "area": "西城"},
    {"id": "drv_007", "name": "吴师傅", "car": "理想L9", "car_type": "大型SUV", "plate": "京A·88007", "rating": 5.0, "pet_friendly_years": 6, "max_weight": 40, "features": ["豪华座驾", "空气净化", "宠物安全带", "视频监控"], "area": "望京"},
    {"id": "drv_008", "name": "郑师傅", "car": "五菱宏光", "car_type": "中型车", "plate": "京A·88008", "rating": 4.5, "pet_friendly_years": 2, "max_weight": 20, "features": ["宽敞后备箱", "笼具"], "area": "丰台"},
]

def _calc_distance(origin: str, destination: str) -> float:
    """模拟距离计算"""
    # 基于地点名称的简单模拟
    known_distances = {
        ("望京", "三里屯"): 8.5,
        ("望京", "国贸"): 12.0,
        ("望京", "朝阳公园"): 6.0,
        ("望京", "奥森"): 5.5,
        ("三里屯", "国贸"): 3.0,
        ("三里屯", "朝阳公园"): 4.0,
        ("中关村", "望京"): 15.0,
        ("国贸", "丰台"): 10.0,
    }
    for (o, d), dist in known_distances.items():
        if (o in origin and d in destination) or (d in origin and o in destination):
            return dist
    return 8.0  # 默认8公里

def estimate_pet_ride(origin: str, destination: str, pet_weight: float = 10) -> Dict[str, Any]:
    """估算打车费用"""
    distance_km = _calc_distance(origin, destination)
    base_fare = 15
    per_km = 2.5
    fare = base_fare + distance_km * per_km
    
    # 根据宠物体重匹配车型和司机
    if pet_weight <= 5:
        car_type = "小型车"
        cage_required = False
    elif pet_weight <= 15:
        car_type = "中型车"
        cage_required = True
    else:
        car_type = "大型SUV"
        cage_required = True
        fare += 10  # 大型车加价
    
    # 找匹配的司机
    suitable_drivers = [d for d in MOCK_DRIVERS if d["max_weight"] >= pet_weight]
    suitable_drivers.sort(key=lambda x: (-x["rating"], -x["pet_friendly_years"]))
    
    return {
        "origin": origin,
        "destination": destination,
        "distance_km": round(distance_km, 1),
        "fare": round(fare, 1),
        "car_type": car_type,
        "cage_required": cage_required,
        "eta": "5-10分钟",
        "available_drivers": len(suitable_drivers),
        "recommended_driver": suitable_drivers[0]["name"] if suitable_drivers else "暂无"
    }

def book_pet_ride(origin: str, destination: str, pet_name: str = "宠物", time: str = "现在") -> Dict[str, Any]:
    """预约打车"""
    estimate = estimate_pet_ride(origin, destination)
    
    # 选择最佳匹配司机
    pet_weight = 10  # 默认
    suitable_drivers = [d for d in MOCK_DRIVERS if d["max_weight"] >= pet_weight]
    suitable_drivers.sort(key=lambda x: (-x["rating"], -x["pet_friendly_years"]))
    driver = suitable_drivers[0] if suitable_drivers else MOCK_DRIVERS[0]
    
    return {
        "ride_id": f"ride_{os.urandom(4).hex()}",
        "status": "pending",
        "origin": origin,
        "destination": destination,
        "pet_name": pet_name,
        "time": time,
        "fare": estimate["fare"],
        "car_type": driver["car_type"],
        "driver_name": driver["name"],
        "car_plate": driver["plate"],
        "car_features": driver["features"],
        "message": f"已为您预约{driver['car_type']}（{driver['name']}），车牌{driver['plate']}，预计{estimate['eta']}到达"
    }

IMPL = {
    "estimate_pet_ride": estimate_pet_ride,
    "book_pet_ride": book_pet_ride
}
