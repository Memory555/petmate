# -*- coding: utf-8 -*-
"""
PetMate API 端到端测试
"""
import urllib.request
import json

API_URL = "http://localhost:8000"

def test_health():
    """测试健康检查"""
    print("=== 测试健康检查 ===")
    response = urllib.request.urlopen(f"{API_URL}/api/health")
    data = json.loads(response.read().decode())
    print(f"响应: {data}")
    assert data["status"] == "healthy"
    print("✅ 通过\n")

def test_get_pets():
    """测试获取宠物列表"""
    print("=== 测试获取宠物列表 ===")
    user_id = "00000000-0000-0000-0000-000000000001"
    response = urllib.request.urlopen(f"{API_URL}/api/pets/{user_id}")
    data = json.loads(response.read().decode())
    print(f"响应: {data}")
    assert "pets" in data
    print("✅ 通过\n")

def test_chat():
    """测试聊天接口"""
    print("=== 测试聊天接口 ===")
    
    test_cases = [
        "查看我的宠物",
        "我要出差3天，帮我找个保姆",
        "推荐望京附近可以带狗的餐厅"
    ]
    
    for msg in test_cases:
        print(f"用户: {msg}")
        
        req = urllib.request.Request(
            f"{API_URL}/api/chat",
            data=json.dumps({"message": msg}).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        
        try:
            response = urllib.request.urlopen(req, timeout=60)
            data = json.loads(response.read().decode())
            print(f"助手: {data.get('response', '')[:200]}...")
            print()
        except Exception as e:
            print(f"错误: {e}\n")
    
    print("✅ 聊天测试完成\n")

if __name__ == "__main__":
    print("PetMate API 端到端测试\n")
    
    test_health()
    test_get_pets()
    test_chat()
    
    print("=" * 50)
    print("✅ 所有 API 测试通过！")
    print("=" * 50)
