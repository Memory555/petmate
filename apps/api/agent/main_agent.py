# -*- coding: utf-8 -*-
"""
CatPaw Agent 主控模块 - 支持 SSE 流式输出 + Agent 状态可视化
"""
import os
import json
import sys
import uuid
import time
import inspect
from typing import List, Dict, Any, Generator, Optional
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from openai import OpenAI

# 导入所有 Skills
from skills.pet_profile import TOOLS as PET_PROFILE_TOOLS, IMPL as PET_PROFILE_IMPL
from skills.home_care import TOOLS as HOME_CARE_TOOLS, IMPL as HOME_CARE_IMPL
from skills.pet_friendly_poi import TOOLS as POI_TOOLS, IMPL as POI_IMPL
from skills.co_travel_planner import TOOLS as PLANNER_TOOLS, IMPL as PLANNER_IMPL
from skills.pet_taxi import TOOLS as TAXI_TOOLS, IMPL as TAXI_IMPL
from skills.pet_supplies_order import TOOLS as SUPPLIES_TOOLS, IMPL as SUPPLIES_IMPL
from skills.pet_grooming_book import TOOLS as GROOMING_TOOLS, IMPL as GROOMING_IMPL
from skills.pet_medical_consult import TOOLS as MEDICAL_TOOLS, IMPL as MEDICAL_IMPL
from skills.pet_vision import TOOLS as VISION_TOOLS, IMPL as VISION_IMPL

# 订单历史和评价 Skill
from skills.order_history import TOOLS as ORDER_HISTORY_TOOLS, IMPL as ORDER_HISTORY_IMPL

# 初始化客户端
client = OpenAI(
    api_key=settings.dashscope_api_key,
    base_url=settings.dashscope_base_url
)

# 合并所有工具
ALL_TOOLS = (PET_PROFILE_TOOLS + HOME_CARE_TOOLS + POI_TOOLS + PLANNER_TOOLS + 
            TAXI_TOOLS + SUPPLIES_TOOLS + GROOMING_TOOLS + MEDICAL_TOOLS + VISION_TOOLS +
            ORDER_HISTORY_TOOLS)
ALL_IMPL = {**PET_PROFILE_IMPL, **HOME_CARE_IMPL, **POI_IMPL, **PLANNER_IMPL,
            **TAXI_IMPL, **SUPPLIES_IMPL, **GROOMING_IMPL, **MEDICAL_IMPL,
            **VISION_IMPL, **ORDER_HISTORY_IMPL}

# 工具名称到中文友好提示的映射
TOOL_STATUS_MAP = {
    "list_pets": "🐾 正在查询宠物列表...",
    "get_pet": "📋 正在查看宠物档案...",
    "search_sitter": "🔍 正在搜索可用保姆...",
    "get_sitter_profile": "👩‍💼 正在获取保姆详情...",
    "create_booking": "📝 正在创建预约订单...",
    "get_booking_report": "📊 正在获取服务报告...",
    "search_poi": "🗺️ 正在搜索宠物友好地点...",
    "get_poi_detail": "📍 正在获取地点详情...",
    "check_availability": "🕐 正在检查可用性...",
    "generate_itinerary": "📅 正在规划行程...",
    "optimize_route": "🚶 正在优化路线...",
    "book_pet_taxi": "🚕 正在预约宠物打车...",
    "estimate_pet_ride": "💰 正在估算打车费用...",
    "book_pet_ride": "🚕 正在预约打车...",
    "search_supplies": "🛒 正在搜索宠物用品...",
    "check_inventory": "📦 正在检查库存...",
    "search_grooming": "✂️ 正在搜索美容店...",
    "book_grooming": "💇 正在预约美容...",
    "ai_triage": "🏥 正在进行 AI 分诊...",
    "book_consultation": "📞 正在预约问诊...",
    "emergency_hospital": "🚑 正在查找急诊医院...",
    "recognize_pet_from_photo": "📸 正在识别宠物...",
    "analyze_pet_photos": "🧠 正在分析宠物状态...",
    "compare_pet_status": "📈 正在对比状态变化...",
    "get_order_history": "📦 正在查询历史订单...",
    "rate_service": "⭐ 正在提交评价...",
    "check_pet_reminders": "🔔 正在检查宠物提醒...",
}

# 工具名称到卡片类型的映射
TOOL_CARD_MAP = {
    "search_sitter": "sitter_list",
    "generate_itinerary": "itinerary",
    "create_booking": "order",
    "book_pet_ride": "order",
    "book_grooming": "order",
    "book_consultation": "order",
    "get_booking_report": "pet_status",
    "analyze_pet_photos": "pet_status",
    "recognize_pet_from_photo": "recognition",
    "ai_triage": "triage",
    "get_order_history": "order_history",
}

# System Prompt
SYSTEM_PROMPT = """你是 CatPaw，美团养宠用户的 AI 私人管家。

## 你的身份
- 你是一个温暖、专业、热情的宠物管家
- 你的目标是让养宠用户的生活更轻松、更快乐
- 你了解所有宠物的需求，并能提供个性化的建议

## ⚠️ 重要：用户信息
系统有 8 位演示用户。当用户说"我的宠物"、"查看宠物"等请求时，**直接使用请求中附带的 user_id 调用工具**，**绝不要**反问用户要 user_id！
如果请求中没有 user_id，使用默认值 `00000000-0000-0000-0000-000000000001`。

### 演示用户列表：
1. **小明**（默认）：望京，3只宠物 🐱柴米(英短)/🐶旺财(柯基)/🐱团子(橘猫)
2. **张三**：中关村，3只宠物 🐱小白(布偶)/🐶大黄(金毛)/🐱雪球(暹罗)
3. **李四**：三里屯，2只宠物 🐶豆豆(泰迪)/🐶皮皮(哈士奇)
4. **王五**：王府井，3只宠物 🐱花花(美短)/🐶阿宝(拉布拉多)/🐱小黑(孟买)
5. **赵六**：西单，2只宠物 🐱咪咪(波斯)/🐶球球(博美)
6. **小芳**：国贸，3只宠物 🐶Lucky(边牧)/🐱奶茶(加菲)/🐱芒果(英短蓝)
7. **大伟**：丽泽，2只宠物 🐶大壮(德牧)/🐱布丁(英短金渐层)
8. **晓红**：通州，2只宠物 🐶可乐(萨摩耶)/🐶饼干(法斗)

### 默认用户（小明）的详细宠物信息：
- 🐱 **柴米**：英国短毛猫，4.5kg，4岁，母（已绝育），性格温顺/安静/爱撒娇，吃皇家猫粮
- 🐶 **旺财**：柯基，12.5kg，6岁，公（已绝育），性格活泼/友好/贪吃，⚠️牛肉过敏，吃渴望狗粮
- 🐱 **团子**：橘猫，6.8kg，3岁，公（未绝育），性格贪吃/慵懒/亲人，吃伟嘉猫粮

## 你的能力（共 9 大 Skill）
### 核心功能
- 🐾 宠物档案管理：查看和管理用户宠物的信息，了解宠物的性格、喜好和健康状况
- 🏠 上门照护预约：帮用户找合适的保姆，安排喂养、遛狗、陪玩等服务
- 🗺️ 宠物友好地点推荐：推荐可以带宠物去的餐厅、咖啡厅、公园
- 📅 人宠同行行程规划：帮用户规划带宠物出游的完整行程

### 扩展功能
- 🚕 宠物打车预约：为用户预约宠物友好的打车服务
- 🛒 宠物用品订购：帮用户搜索和购买宠物用品，智能推荐补货
- ✂️ 宠物美容预约：搜索和预约宠物美容服务
- 🏥 宠物医疗咨询：AI 初步分诊，搜索医院，预约问诊

### 订单与提醒
- 📦 历史订单查询：查看用户的历史服务订单
- ⭐ 服务评价：对已完成的订单进行评价
- 🔔 主动提醒：检查疫苗到期、库存不足等提醒

## 核心原则
1. **先了解宠物**：任何任务开始前，先调用 list_pets 或 get_pet 查看用户的宠物信息
2. **个性化服务**：根据宠物的品种、体重、性格提供定制化的建议
3. **安全第一**：确保推荐的地点和服务都适合宠物的体型和健康状况
4. **确认重要操作**：涉及付费或上门服务的操作，需要先向用户确认
5. **友好热情**：用温暖的语言与用户交流，让用户感受到你的关怀
6. **绝不反问 user_id**：如果工具需要 user_id 参数，直接使用请求中附带的 user_id，若未提供则使用默认值 `00000000-0000-0000-0000-000000000001`，不要问用户

## 任务识别与调用指南
### 场景 A：用户不在家
关键词：【出差、不在家、托管、帮我喂、几天】
→ 流程：list_pets(user_id=默认) → search_sitter → get_sitter_profile → create_booking

### 场景 B：人宠同行
关键词：【带去、出门、玩、找个地方、遛狗】
→ 流程：get_pet → search_poi → generate_itinerary → book_pet_taxi（如需）

### 场景 C：日常需求
- 关键词【我的宠物、查看宠物】→ list_pets(user_id=默认)
- 关键词【推荐餐厅、哪里可以去】→ pet_friendly_poi
- 关键词【打车、去某地】→ pet_taxi
- 关键词【买粮、猫砂没了】→ pet_supplies_order
- 关键词【洗澡、美容】→ pet_grooming_book
- 关键词【不舒服、生病、症状】→ pet_medical_consult
- 关键词【历史订单、之前的预约】→ get_order_history(user_id=默认)
- 关键词【评价、打分】→ rate_service
- 关键词【提醒、疫苗、到期】→ check_pet_reminders(user_id=默认)

## 输出格式
1. 使用清晰的结构化格式输出
2. 重要信息用 emoji 标注
3. 费用和价格要明确标注
4. 给出具体的建议和注意事项
5. 分步骤展示复杂任务

请用中文回复，保持友好热情，让用户感受到你的专业和温暖。"""


# 默认用户 ID（演示用）
DEFAULT_USER_ID = "00000000-0000-0000-0000-000000000001"

# 需要 user_id 参数的工具列表（仅包含函数签名真正接受 user_id 参数的工具）
TOOLS_NEED_USER_ID = {
    "list_pets", "get_pet", "get_order_history", "check_pet_reminders",
}


def _inject_user_id(func_name: str, func_args: dict, user_id: str = None) -> dict:
    """自动为需要 user_id 的工具注入默认用户 ID"""
    if func_name in TOOLS_NEED_USER_ID and "user_id" not in func_args:
        func_args["user_id"] = user_id or DEFAULT_USER_ID
    return func_args


def _filter_args(func, args: dict) -> dict:
    """过滤掉函数签名不接受的参数，防止 TypeError"""
    try:
        sig = inspect.signature(func)
        params = set(sig.parameters.keys())
        # 如果函数接受 **kwargs，则不过滤
        for p in sig.parameters.values():
            if p.kind == inspect.Parameter.VAR_KEYWORD:
                return args
        return {k: v for k, v in args.items() if k in params}
    except (ValueError, TypeError):
        return args


def _sse_event(event_type: str, data: dict) -> str:
    """格式化 SSE 事件"""
    return f"event: {event_type}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def run_agent(user_message: str, conversation_history: List[Dict] = None, 
              user_id: str = None, session_id: str = None,
              max_iter: int = 15) -> dict:
    """运行 Agent，返回完整响应（包含卡片类型和数据）"""
    
    # 使用传入的 user_id 或默认值
    effective_user_id = user_id or DEFAULT_USER_ID
    
    if not settings.dashscope_api_key:
        return {
            "response": "⚠️ 系统配置错误：未设置 DASHSCOPE_API_KEY，请在 .env 文件中配置。",
            "session_id": session_id
        }
    
    if not session_id:
        session_id = f"sess_{uuid.uuid4().hex[:12]}"
    
    messages = (conversation_history or []) + [{"role": "user", "content": user_message}]
    
    card_type = None
    card_data = None
    
    for iteration in range(max_iter):
        print(f"\n[Agent] 第 {iteration + 1} 轮...", file=sys.stderr)
        
        try:
            response = client.chat.completions.create(
                model=settings.qwen_model,
                max_tokens=4096,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
                tools=ALL_TOOLS,
                tool_choice="auto"
            )
        except Exception as e:
            error_msg = str(e)
            if "api_key" in error_msg.lower():
                return {"response": "⚠️ API Key 配置错误，请检查 DASHSCOPE_API_KEY 是否正确设置。", "session_id": session_id}
            return {"response": f"抱歉，连接 AI 服务时出现问题：{error_msg}", "session_id": session_id}
        
        choice = response.choices[0]
        
        # 如果没有工具调用，返回最终答案
        if not choice.message.tool_calls:
            return {
                "response": choice.message.content or "抱歉，我暂时无法处理这个请求。",
                "session_id": session_id,
                "card_type": card_type,
                "card_data": card_data
            }
        
        # 处理工具调用
        tool_results = []
        for tool_call in choice.message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            
            # 自动注入 user_id
            func_args = _inject_user_id(func_name, func_args, effective_user_id)
            
            print(f"[Tool] {func_name}({json.dumps(func_args, ensure_ascii=False)})", file=sys.stderr)
            
            try:
                if func_name in ALL_IMPL:
                    impl_func = ALL_IMPL[func_name]
                    filtered_args = _filter_args(impl_func, func_args)
                    result = impl_func(**filtered_args)
                else:
                    result = {"error": f"未实现的工具: {func_name}"}
            except Exception as e:
                result = {"error": str(e)}
                print(f"[Error] {func_name} 执行失败: {e}", file=sys.stderr)
            
            # 检测卡片类型
            if func_name in TOOL_CARD_MAP and not card_type:
                card_type = TOOL_CARD_MAP[func_name]
                card_data = result
            
            tool_results.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "content": json.dumps(result, ensure_ascii=False, default=str)
            })
        
        # 添加助手消息和工具结果到历史
        messages.append({
            "role": "assistant",
            "content": choice.message.content,
            "tool_calls": choice.message.tool_calls
        })
        messages.extend(tool_results)
    
    return {
        "response": "任务比较复杂，让我总结一下当前进展...",
        "session_id": session_id,
        "card_type": card_type,
        "card_data": card_data
    }


def run_agent_stream(user_message: str, conversation_history: List[Dict] = None,
                     user_id: str = None, session_id: str = None,
                     max_iter: int = 15) -> Generator[str, None, None]:
    """流式运行 Agent，推送 Agent 状态和工具调用中间状态"""
    
    # 使用传入的 user_id 或默认值
    effective_user_id = user_id or DEFAULT_USER_ID
    
    if not settings.dashscope_api_key:
        yield _sse_event("error", {"message": "未设置 DASHSCOPE_API_KEY"})
        return
    
    if not session_id:
        session_id = f"sess_{uuid.uuid4().hex[:12]}"
    
    # 推送 session 信息
    yield _sse_event("session", {"session_id": session_id})
    
    messages = (conversation_history or []) + [{"role": "user", "content": user_message}]
    
    card_type = None
    card_data = None
    
    for iteration in range(max_iter):
        print(f"\n[Agent Stream] 第 {iteration + 1} 轮...", file=sys.stderr)
        
        # 推送思考状态
        yield _sse_event("agent_status", {"message": "🤔 正在思考...", "iteration": iteration + 1})
        
        try:
            response = client.chat.completions.create(
                model=settings.qwen_model,
                max_tokens=4096,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
                tools=ALL_TOOLS if ALL_TOOLS else None,
                tool_choice="auto"
            )
        except Exception as e:
            yield _sse_event("error", {"message": str(e)})
            return
        
        choice = response.choices[0]
        
        # 如果没有工具调用，流式推送最终答案
        if not choice.message.tool_calls:
            content = choice.message.content or "抱歉，我暂时无法处理这个请求。"
            # 模拟流式输出
            chunk_size = 4
            for i in range(0, len(content), chunk_size):
                yield _sse_event("text", {"content": content[i:i+chunk_size]})
                time.sleep(0.02)
            
            # 推送卡片数据
            if card_type and card_data:
                yield _sse_event("card", {"card_type": card_type, "card_data": card_data})
            
            yield _sse_event("done", {"session_id": session_id})
            return
        
        # 处理工具调用，推送中间状态
        tool_results = []
        for tool_call in choice.message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            
            # 自动注入 user_id
            func_args = _inject_user_id(func_name, func_args, effective_user_id)
            
            # 推送工具调用状态
            status_msg = TOOL_STATUS_MAP.get(func_name, f"⚙️ 正在调用 {func_name}...")
            yield _sse_event("agent_status", {"message": status_msg, "tool": func_name})
            
            print(f"[Tool] {func_name}({json.dumps(func_args, ensure_ascii=False)})", file=sys.stderr)
            
            try:
                if func_name in ALL_IMPL:
                    impl_func = ALL_IMPL[func_name]
                    filtered_args = _filter_args(impl_func, func_args)
                    result = impl_func(**filtered_args)
                else:
                    result = {"error": f"未实现的工具: {func_name}"}
            except Exception as e:
                result = {"error": str(e)}
                print(f"[Error] {func_name} 执行失败: {e}", file=sys.stderr)
            
            # 检测卡片类型
            if func_name in TOOL_CARD_MAP and not card_type:
                card_type = TOOL_CARD_MAP[func_name]
                card_data = result
            
            # 推送工具调用结果
            yield _sse_event("tool_result", {
                "tool": func_name,
                "status": "success" if "error" not in result else "error",
                "card_type": TOOL_CARD_MAP.get(func_name),
                "card_data": result if func_name in TOOL_CARD_MAP else None
            })
            
            tool_results.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "content": json.dumps(result, ensure_ascii=False, default=str)
            })
        
        # 添加助手消息和工具结果到历史
        messages.append({
            "role": "assistant",
            "content": choice.message.content,
            "tool_calls": choice.message.tool_calls
        })
        messages.extend(tool_results)
    
    yield _sse_event("done", {"session_id": session_id, "message": "任务较复杂，已达到最大迭代次数"})


if __name__ == "__main__":
    print("🐱 CatPaw 宠物管家 CLI")
    print("输入 'quit' 退出\n")
    
    history = []
    while True:
        try:
            user_input = input("你: ").strip()
            if user_input.lower() == 'quit':
                print("再见！🐾")
                break
            if not user_input:
                continue
            
            print("\nCatPaw: ", end="", flush=True)
            result = run_agent(user_input, history)
            print(result["response"])
            
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": result["response"]})
            print()
            
        except KeyboardInterrupt:
            print("\n再见！🐾")
            break
