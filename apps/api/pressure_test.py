# -*- coding: utf-8 -*-
"""
PetMate 压力测试脚本

运行全链路测试，验证系统稳定性
"""
import sys
import os
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.getcwd()), ".env"))

import urllib.request
import json

API_URL = "http://localhost:8000"


def chat(message: str, timeout: int = 60) -> dict:
    """发送聊天请求"""
    req = urllib.request.Request(
        f"{API_URL}/api/chat",
        data=json.dumps({"message": message}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    start = time.time()
    response = urllib.request.urlopen(req, timeout=timeout)
    data = json.loads(response.read().decode())
    elapsed = time.time() - start
    return {"response": data.get('response', ''), "time": elapsed}


def test_scenario(name: str, messages: list) -> dict:
    """测试一个场景"""
    results = []
    for msg in messages:
        try:
            result = chat(msg)
            results.append({
                "message": msg,
                "success": True,
                "time": result["time"],
                "response_length": len(result["response"])
            })
        except Exception as e:
            results.append({
                "message": msg,
                "success": False,
                "error": str(e)
            })
    
    success_count = sum(1 for r in results if r["success"])
    times = [r["time"] for r in results if r["success"]]
    
    return {
        "name": name,
        "total": len(messages),
        "success": success_count,
        "failed": len(messages) - success_count,
        "avg_time": statistics.mean(times) if times else 0,
        "max_time": max(times) if times else 0,
        "min_time": min(times) if times else 0,
        "results": results
    }


def run_pressure_test(rounds: int = 3, concurrent: int = 1):
    """运行压力测试"""
    
    print("\n" + "=" * 60)
    print("PetMate 压力测试")
    print("=" * 60)
    print(f"轮次: {rounds}, 并发: {concurrent}")
    print()
    
    # 测试场景
    scenarios = {
        "场景A-档案管理": ["查看我的宠物", "查看柴米的档案"],
        "场景B-上门照护": ["我要出差3天，帮我找个保姆", "就选王阿姨吧"],
        "场景C-地点推荐": ["推荐望京附近可以带狗的餐厅"],
        "场景D-行程规划": ["带旺财去望京玩，帮我规划行程"],
        "场景E-宠物打车": ["从望京到三里屯的宠物打车费用"],
        "场景F-用品订购": ["我家猫粮快没了，有什么推荐"],
        "场景G-美容预约": ["帮柴米预约洗澡"],
        "场景H-医疗咨询": ["我家猫有点呕吐，该怎么办"],
    }
    
    all_results = {}
    
    for round_num in range(1, rounds + 1):
        print(f"\n--- 第 {round_num}/{rounds} 轮 ---")
        round_results = {}
        
        for name, messages in scenarios.items():
            print(f"测试 {name}...", end=" ", flush=True)
            result = test_scenario(name, messages)
            round_results[name] = result
            
            status = "✅" if result["failed"] == 0 else "⚠️"
            print(f"{status} {result['success']}/{result['total']} 通过, "
                  f"平均 {result['avg_time']:.2f}s")
        
        all_results[f"round_{round_num}"] = round_results
    
    # 汇总统计
    print("\n" + "=" * 60)
    print("测试汇总")
    print("=" * 60)
    
    total_tests = 0
    total_success = 0
    all_times = []
    
    for round_name, round_data in all_results.items():
        for name, result in round_data.items():
            total_tests += result["total"]
            total_success += result["success"]
            if result["avg_time"] > 0:
                all_times.append(result["avg_time"])
    
    print(f"总测试数: {total_tests}")
    print(f"成功数: {total_success}")
    print(f"失败数: {total_tests - total_success}")
    print(f"成功率: {total_success/total_tests*100:.1f}%")
    print(f"平均响应时间: {statistics.mean(all_times):.2f}s")
    print(f"最大响应时间: {max(all_times):.2f}s")
    
    # 生成报告
    report = {
        "summary": {
            "total_tests": total_tests,
            "success": total_success,
            "failed": total_tests - total_success,
            "success_rate": f"{total_success/total_tests*100:.1f}%",
            "avg_response_time": f"{statistics.mean(all_times):.2f}s"
        },
        "details": all_results
    }
    
    # 保存报告
    report_path = os.path.join(os.path.dirname(__file__), "pressure_test_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n报告已保存: {report_path}")
    
    return report


if __name__ == "__main__":
    # 先检查服务
    try:
        urllib.request.urlopen(f"{API_URL}/api/health", timeout=5)
    except:
        print("❌ 服务未启动，请先运行: python start_server.py")
        sys.exit(1)
    
    # 运行测试
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    run_pressure_test(rounds=rounds)
