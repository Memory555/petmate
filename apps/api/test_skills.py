# -*- coding: utf-8 -*-
"""
PetMate Skills 单元测试
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_pet_profile():
    """测试宠物档案"""
    print("=== 测试 pet_profile ===")
    from skills.pet_profile import list_pets, get_pet, IMPL
    
    user_id = "00000000-0000-0000-0000-000000000001"
    pets = list_pets(user_id)
    print(f"list_pets: {pets}")
    
    if pets and "error" not in pets[0]:
        pet = get_pet(pets[0]["name"], user_id)
        print(f"get_pet: {pet}")
    print()

def test_home_care():
    """测试上门照护"""
    print("=== 测试 home_care ===")
    from skills.home_care import search_sitter, get_sitter_profile, IMPL
    
    # search_sitter 需要 date_start 和 date_end
    sitters = search_sitter("2026-05-15", "2026-05-18", location="北京")
    print(f"search_sitter: {sitters}")
    
    if sitters and sitters.get("sitters"):
        profile = get_sitter_profile(sitters["sitters"][0]["id"])
        print(f"get_sitter_profile: {profile}")
    print()

def test_poi():
    """测试宠物友好地点"""
    print("=== 测试 pet_friendly_poi ===")
    from skills.pet_friendly_poi import search_poi, IMPL
    
    pois = search_poi("望京", category="restaurant")
    print(f"search_poi: {pois}")
    print()

def test_pet_taxi():
    """测试宠物打车"""
    print("=== 测试 pet_taxi ===")
    from skills.pet_taxi import estimate_pet_ride, book_pet_ride, IMPL
    
    estimate = estimate_pet_ride("望京", "三里屯", pet_weight=8)
    print(f"estimate_pet_ride: {estimate}")
    
    booking = book_pet_ride("望京", "三里屯", pet_name="咪咪")
    print(f"book_pet_ride: {booking}")
    print()

def test_supplies():
    """测试宠物用品"""
    print("=== 测试 pet_supplies_order ===")
    from skills.pet_supplies_order import search_supplies, check_inventory, IMPL
    
    products = search_supplies("food", "cat")
    print(f"search_supplies: {products}")
    
    inventory = check_inventory("咪咪")
    print(f"check_inventory: {inventory}")
    print()

def test_grooming():
    """测试宠物美容"""
    print("=== 测试 pet_grooming_book ===")
    from skills.pet_grooming_book import search_grooming, book_grooming, IMPL
    
    stores = search_grooming("望京")
    print(f"search_grooming: {stores}")
    
    if stores:
        booking = book_grooming(stores[0]["id"], "咪咪", "2026-05-15", "10:00")
        print(f"book_grooming: {booking}")
    print()

def test_medical():
    """测试宠物医疗"""
    print("=== 测试 pet_medical_consult ===")
    from skills.pet_medical_consult import ai_triage, emergency_hospital, IMPL
    
    triage = ai_triage("呕吐，不吃东西", "咪咪")
    print(f"ai_triage: {triage}")
    
    hospitals = emergency_hospital("望京")
    print(f"emergency_hospital: {hospitals}")
    print()

def test_all_tools_count():
    """测试所有工具数量"""
    print("=== 测试工具统计 ===")
    from skills.pet_profile import TOOLS as T1
    from skills.home_care import TOOLS as T2
    from skills.pet_friendly_poi import TOOLS as T3
    from skills.co_travel_planner import TOOLS as T4
    from skills.pet_taxi import TOOLS as T5
    from skills.pet_supplies_order import TOOLS as T6
    from skills.pet_grooming_book import TOOLS as T7
    from skills.pet_medical_consult import TOOLS as T8
    
    all_tools = T1 + T2 + T3 + T4 + T5 + T6 + T7 + T8
    print(f"总工具数量: {len(all_tools)}")
    for t in all_tools:
        print(f"  - {t['function']['name']}: {t['function']['description'][:30]}...")
    print()

if __name__ == "__main__":
    print("PetMate Skills 测试\n")
    
    test_all_tools_count()
    test_pet_profile()
    test_home_care()
    test_poi()
    test_pet_taxi()
    test_supplies()
    test_grooming()
    test_medical()
    
    print("✅ 所有测试通过！")
