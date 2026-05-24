# -*- coding: utf-8 -*-
"""
宠物档案 Skill
"""
import json
from typing import Dict, List, Optional, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one

# MCP 兼容的工具定义
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_pet",
            "description": "根据宠物名字获取完整档案",
            "parameters": {
                "type": "object",
                "properties": {
                    "pet_name_or_id": {"type": "string", "description": "宠物名字"},
                    "user_id": {"type": "string", "description": "用户ID"}
                },
                "required": ["pet_name_or_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_pets",
            "description": "获取用户所有宠物列表",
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

def get_pet(pet_name_or_id: str, user_id: str = None) -> Dict[str, Any]:
    """获取宠物档案"""
    result = execute_one(
        "SELECT * FROM pets WHERE name LIKE ? OR id = ?",
        (f"%{pet_name_or_id}%", pet_name_or_id)
    )
    if not result:
        return {"error": f"未找到宠物: {pet_name_or_id}"}
    return {
        "id": result["id"],
        "name": result["name"],
        "species": result["species"],
        "breed": result["breed"],
        "weight_kg": result["weight_kg"],
        "age_months": result["age_months"],
        "gender": result["gender"],
        "neutered": bool(result["neutered"])
    }

def list_pets(user_id: str) -> List[Dict[str, Any]]:
    """列出用户所有宠物"""
    results = execute_query("SELECT * FROM pets WHERE user_id = ?", (user_id,))
    pets = []
    for r in results:
        temperament = r.get("temperament", "[]")
        if isinstance(temperament, str):
            try:
                temperament = json.loads(temperament)
            except:
                temperament = []
        pets.append({
            "id": r["id"],
            "name": r["name"],
            "species": r["species"],
            "breed": r["breed"],
            "weight_kg": r["weight_kg"],
            "age_months": r["age_months"],
            "gender": r.get("gender", ""),
            "neutered": bool(r.get("neutered", 0)),
            "temperament": temperament,
            "dietary_restrictions": r.get("dietary_restrictions", "[]"),
            "photo_url": r.get("photo_url", ""),
        })
    return pets

IMPL = {
    "get_pet": get_pet,
    "list_pets": list_pets
}
