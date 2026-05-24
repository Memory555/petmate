# -*- coding: utf-8 -*-
"""
宠物用品订购 Skill - v2.1 扩充版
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
            "name": "search_supplies",
            "description": "搜索宠物用品",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "用品类别: food, litter, toy, medicine, accessory"},
                    "pet_species": {"type": "string", "description": "宠物类型: cat, dog, rabbit, hamster"}
                },
                "required": ["category"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "检查宠物用品库存，预测是否需要补货",
            "parameters": {
                "type": "object",
                "properties": {
                    "pet_name": {"type": "string", "description": "宠物名"}
                },
                "required": ["pet_name"]
            }
        }
    }
]

# 模拟商品数据（12→28件）
MOCK_PRODUCTS = {
    "food": [
        {"id": "food_001", "name": "皇家猫粮 2kg", "price": 128, "species": "cat", "brand": "皇家"},
        {"id": "food_002", "name": "渴望狗粮 5kg", "price": 358, "species": "dog", "brand": "渴望"},
        {"id": "food_003", "name": "冠能猫粮 1.5kg", "price": 89, "species": "cat", "brand": "冠能"},
        {"id": "food_004", "name": "GO! 九种肉猫粮 4.5kg", "price": 289, "species": "cat", "brand": "GO!"},
        {"id": "food_005", "name": "比瑞吉狗粮 3kg", "price": 108, "species": "dog", "brand": "比瑞吉"},
        {"id": "food_006", "name": "发育宝猫粮 2kg", "price": 158, "species": "cat", "brand": "发育宝"},
        {"id": "food_007", "name": "伟嘉猫粮 1.2kg", "price": 49, "species": "cat", "brand": "伟嘉"},
        {"id": "food_008", "name": "马祖瑞兔粮 2kg", "price": 68, "species": "rabbit", "brand": "马祖瑞"},
        {"id": "food_009", "name": "仓鼠主粮 500g", "price": 28, "species": "hamster", "brand": "伟嘉"},
    ],
    "litter": [
        {"id": "litter_001", "name": "豆腐猫砂 6L", "price": 45, "species": "cat", "brand": "洁珊"},
        {"id": "litter_002", "name": "膨润土猫砂 10L", "price": 28, "species": "cat", "brand": "Ever Clean"},
        {"id": "litter_003", "name": "混合猫砂 4L", "price": 52, "species": "cat", "brand": "pidan"},
        {"id": "litter_004", "name": "松木猫砂 7L", "price": 35, "species": "cat", "brand": "Feline Pine"},
    ],
    "toy": [
        {"id": "toy_001", "name": "逗猫棒套装", "price": 25, "species": "cat", "brand": "猫猫乐"},
        {"id": "toy_002", "name": "狗狗飞盘", "price": 35, "species": "dog", "brand": "Kong"},
        {"id": "toy_003", "name": "猫隧道", "price": 58, "species": "cat", "brand": "pidan"},
        {"id": "toy_004", "name": "磨牙骨", "price": 28, "species": "dog", "brand": "Kong"},
        {"id": "toy_005", "name": "激光笔", "price": 19, "species": "cat", "brand": "通用"},
        {"id": "toy_006", "name": "漏食球", "price": 32, "species": "dog", "brand": "Kong"},
        {"id": "toy_007", "name": "兔子啃咬木块", "price": 15, "species": "rabbit", "brand": "通用"},
        {"id": "toy_008", "name": "仓鼠跑轮", "price": 22, "species": "hamster", "brand": "通用"},
    ],
    "medicine": [
        {"id": "med_001", "name": "体内驱虫药", "price": 68, "species": "all", "brand": "拜耳"},
        {"id": "med_002", "name": "体外驱虫滴剂", "price": 88, "species": "all", "brand": "福来恩"},
        {"id": "med_003", "name": "益生菌调理肠胃", "price": 45, "species": "all", "brand": "麦德氏"},
        {"id": "med_004", "name": "营养膏", "price": 38, "species": "cat", "brand": "红狗"},
        {"id": "med_005", "name": "关节保健片", "price": 128, "species": "dog", "brand": "Dasuquin"},
    ],
    "accessory": [
        {"id": "acc_001", "name": "猫砂盆(封闭式)", "price": 89, "species": "cat", "brand": "pidan"},
        {"id": "acc_002", "name": "宠物饮水机", "price": 128, "species": "all", "brand": "小佩"},
        {"id": "acc_003", "name": "自动喂食器", "price": 258, "species": "all", "brand": "小佩"},
        {"id": "acc_004", "name": "牵引绳+胸背带", "price": 48, "species": "dog", "brand": "Ruffwear"},
        {"id": "acc_005", "name": "猫爬架(中号)", "price": 189, "species": "cat", "brand": "猫猫乐"},
        {"id": "acc_006", "name": "宠物窝(棉垫)", "price": 68, "species": "all", "brand": "通用"},
    ]
}

def search_supplies(category: str, pet_species: str = None) -> List[Dict[str, Any]]:
    """搜索宠物用品"""
    products = MOCK_PRODUCTS.get(category, [])
    
    if pet_species:
        products = [p for p in products if p.get("species") in [pet_species, "all"]]
    
    return products

def check_inventory(pet_name: str) -> Dict[str, Any]:
    """检查库存和补货建议"""
    # 模拟库存检查 - 根据宠物名生成不同结果
    pet_name_lower = pet_name.lower()
    
    # 狗狗特殊库存
    dog_keywords = ["旺财", "大黄", "阿宝", "lucky", "大壮", "可乐", "饼干", "皮皮", "豆豆", "球球"]
    is_dog = any(kw in pet_name_lower for kw in dog_keywords)
    
    if is_dog:
        return {
            "pet_name": pet_name,
            "inventory_status": "low",
            "items_needed": [
                {"item": "狗粮", "current": "0.8kg", "suggested": "5kg", "urgency": "high", "recommend": "渴望狗粮 5kg ¥358"},
                {"item": "磨牙骨", "current": "0个", "suggested": "2个", "urgency": "medium", "recommend": "Kong磨牙骨 ¥28"},
                {"item": "牵引绳", "current": "磨损", "suggested": "更换", "urgency": "medium", "recommend": "Ruffwear牵引绳 ¥48"},
            ],
            "message": f"{pet_name}的狗粮库存较低，建议尽快补货"
        }
    else:
        return {
            "pet_name": pet_name,
            "inventory_status": "low",
            "items_needed": [
                {"item": "猫粮", "current": "0.5kg", "suggested": "2kg", "urgency": "high", "recommend": "皇家猫粮 2kg ¥128"},
                {"item": "猫砂", "current": "2L", "suggested": "6L", "urgency": "medium", "recommend": "豆腐猫砂 6L ¥45"},
                {"item": "驱虫药", "current": "0", "suggested": "1盒", "urgency": "high", "recommend": "拜耳体内驱虫 ¥68"},
            ],
            "message": f"{pet_name}的猫粮库存较低，建议尽快补货"
        }

IMPL = {
    "search_supplies": search_supplies,
    "check_inventory": check_inventory
}
