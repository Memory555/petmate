# -*- coding: utf-8 -*-
"""
宠物视觉识别 Skill - 基于 Qwen-VL
"""
import json
import base64
from typing import Dict, List, Optional, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import execute_query, execute_one
from config import settings
from openai import OpenAI

# 延迟初始化 Qwen-VL 客户端
_vl_client = None

def get_vl_client():
    global _vl_client
    if _vl_client is None and settings.dashscope_api_key:
        _vl_client = OpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url
        )
    return _vl_client


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "recognize_pet_from_photo",
            "description": "从照片识别宠物信息（品种、体重、颜色、性格等），用于快速建立宠物档案",
            "parameters": {
                "type": "object",
                "properties": {
                    "image_base64": {"type": "string", "description": "Base64 编码的图片数据"},
                    "image_url": {"type": "string", "description": "图片 URL（二选一）"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_pet_photos",
            "description": "分析宠物照片，解读宠物状态（情绪、健康迹象、活动情况），用于上门照护报告",
            "parameters": {
                "type": "object",
                "properties": {
                    "photos": {"type": "array", "items": {"type": "string"}, "description": "图片列表（base64 或 URL）"},
                    "pet_name": {"type": "string", "description": "宠物名字"},
                    "context": {"type": "string", "description": "上下文信息，如'上门照护第2天'"}
                },
                "required": ["photos"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_pet_status",
            "description": "对比宠物状态变化，分析趋势",
            "parameters": {
                "type": "object",
                "properties": {
                    "current_analysis": {"type": "object", "description": "当前分析结果"},
                    "previous_analysis": {"type": "object", "description": "上次分析结果"}
                },
                "required": ["current_analysis", "previous_analysis"]
            }
        }
    }
]


def recognize_pet_from_photo(image_base64: str = None, image_url: str = None) -> Dict[str, Any]:
    """
    从照片识别宠物信息
    
    Args:
        image_base64: Base64 编码的图片
        image_url: 图片 URL
    
    Returns:
        识别结果，包含品种、体重估算、颜色、性格等
    """
    client = get_vl_client()
    
    if not client:
        return {
            "error": "Qwen-VL 服务未配置",
            "fallback": True,
            "message": "请检查 DASHSCOPE_API_KEY 配置"
        }
    
    # 构建图片内容
    if image_url:
        image_content = {
            "type": "image_url",
            "image_url": {"url": image_url}
        }
    elif image_base64:
        # 检测图片格式
        if image_base64.startswith("data:"):
            # 已经是 data URL 格式
            image_content = {
                "type": "image_url",
                "image_url": {"url": image_base64}
            }
        else:
            # 添加前缀
            image_content = {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
            }
    else:
        return {"error": "请提供图片（image_base64 或 image_url）"}
    
    prompt = """你是一个专业的宠物识别专家。请仔细观察这张图片中的宠物，并分析以下信息：

1. **宠物类型**：猫、狗、或其他
2. **品种**：尽可能精确地识别品种
3. **颜色/花色**：描述毛色特征
4. **体型估算**：根据画面参考估算体型（小型/中型/大型）和大概体重
5. **年龄迹象**：幼年/成年/老年（根据外观判断）
6. **性格特征**：从表情、姿态推测性格（活泼/安静/温顺/警惕等）
7. **健康状况**：观察毛发、眼睛、体型等健康指标

请以 JSON 格式返回结果：
{
    "pet_type": "cat/dog/other",
    "species_guess": "品种猜测",
    "confidence": 0.85,
    "color": "颜色描述",
    "size": "small/medium/large",
    "estimated_weight_kg": 5.0,
    "age_group": "young/adult/senior",
    "personality": ["活泼", "好奇"],
    "health_notes": "外观健康，毛发光泽",
    "suggestions": "建议进行疫苗接种检查"
}

如果图片中没有宠物或无法识别，请返回：
{
    "error": "无法识别宠物",
    "reason": "原因说明"
}

只输出 JSON，不要有其他文字。"""

    try:
        response = client.chat.completions.create(
            model=settings.qwen_vl_model,
            messages=[{
                "role": "user",
                "content": [
                    image_content,
                    {"type": "text", "text": prompt}
                ]
            }],
            max_tokens=1024
        )
        
        raw_content = response.choices[0].message.content
        
        # 处理模型返回空内容的情况（模型名错误、内容审核拒绝等）
        if not raw_content:
            finish_reason = response.choices[0].finish_reason if response.choices else "unknown"
            return {
                "error": "模型未返回有效内容，可能是模型名错误或图片被审核拒绝",
                "error_code": "EmptyResponse",
                "fallback": True,
                "message": f"模型 {settings.qwen_vl_model} 返回为空（finish_reason: {finish_reason}），请检查模型配置是否正确",
                **_get_mock_recognition()
            }
        
        result_text = raw_content.strip()
        
        # 移除可能的 markdown 代码块
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1])
        
        result = json.loads(result_text)
        
        # 添加成功标记
        result["success"] = True
        result["model"] = settings.qwen_vl_model
        
        return result
        
    except json.JSONDecodeError as e:
        return {
            "error": "解析失败",
            "raw_response": result_text[:500] if 'result_text' in dir() else "",
            "message": "AI 返回格式异常，请重试"
        }
    except Exception as e:
        error_str = str(e)
        # 针对 IPInfringementSuspect（图片涉及知识产权侵权）提供友好提示
        if "IPInfringementSuspect" in error_str:
            return {
                "error": "图片内容审核未通过，可能涉及版权保护内容，请更换图片后重试",
                "error_code": "IPInfringementSuspect",
                "fallback": True,
                "message": "您上传的图片未能通过内容审核，建议拍摄您自己的宠物照片再试",
                **_get_mock_recognition()
            }
        # 针对内容安全审核不通过的其他情况
        if "DataInspectionFailed" in error_str or "content_filter" in error_str.lower():
            return {
                "error": "图片内容审核未通过，请更换图片后重试",
                "error_code": "ContentFilter",
                "fallback": True,
                "message": "图片未能通过内容安全审核，请确认图片内容后重试",
                **_get_mock_recognition()
            }
        # 针对图片格式/大小问题
        if "InvalidImage" in error_str or "image" in error_str.lower() and "invalid" in error_str.lower():
            return {
                "error": "图片格式不支持或图片过大",
                "error_code": "InvalidImage",
                "message": "请上传 JPG/PNG 格式且小于 5MB 的图片"
            }
        return {
            "error": error_str,
            "message": "识别服务暂时不可用，请稍后重试"
        }


def analyze_pet_photos(photos: List[str], pet_name: str = "宠物", context: str = "") -> Dict[str, Any]:
    """
    分析宠物照片，解读宠物状态
    
    Args:
        photos: 图片列表（base64 或 URL）
        pet_name: 宠物名字
        context: 上下文信息
    
    Returns:
        状态分析结果
    """
    client = get_vl_client()
    
    if not client:
        return {
            "error": "Qwen-VL 服务未配置",
            "fallback": _get_mock_analysis(pet_name)
        }
    
    if not photos:
        return {"error": "请提供至少一张照片"}
    
    # 构建消息内容
    content = []
    
    for i, photo in enumerate(photos[:4]):  # 最多处理 4 张
        if photo.startswith("http"):
            content.append({
                "type": "image_url",
                "image_url": {"url": photo}
            })
        elif photo.startswith("data:"):
            content.append({
                "type": "image_url",
                "image_url": {"url": photo}
            })
        else:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{photo}"}
            })
    
    prompt = f"""你是一个专业的宠物行为和健康分析师。请分析这些照片中 **{pet_name}** 的状态。

上下文：{context or '日常照护'}

请从以下维度分析：

1. **情绪状态**：开心/放松/焦虑/无聊/警惕/疲惫
2. **活动水平**：活跃/正常/慵懒/嗜睡
3. **健康迹象**：
   - 毛发状态：光泽/干燥/打结
   - 眼睛：明亮/有分泌物/无神
   - 体态：正常/偏瘦/偏胖
   - 整体评分：1-10 分
4. **行为解读**：根据姿态和表情推测宠物的想法
5. **注意事项**：是否有需要关注的细节

请以 JSON 格式返回：
{{
    "pet_name": "{pet_name}",
    "emotion": {{
        "primary": "开心",
        "secondary": ["放松", "满足"],
        "emoji": "😊"
    }},
    "activity": {{
        "level": "活跃",
        "description": "精神状态很好，对新玩具很感兴趣"
    }},
    "health": {{
        "coat": "光泽",
        "eyes": "明亮",
        "body": "正常",
        "score": 9,
        "warnings": []
    }},
    "behavior_interpretation": "宠物看起来很开心，可能刚玩过或吃过",
    "suggestions": ["继续保持当前的活动量", "注意补充水分"],
    "summary": "{pet_name} 状态良好，精神饱满，外观健康"
}}

只输出 JSON。"""

    try:
        response = client.chat.completions.create(
            model=settings.qwen_vl_model,
            messages=[{
                "role": "user",
                "content": content + [{"type": "text", "text": prompt}]
            }],
            max_tokens=1024
        )
        
        raw_content = response.choices[0].message.content
        
        # 处理模型返回空内容的情况
        if not raw_content:
            finish_reason = response.choices[0].finish_reason if response.choices else "unknown"
            return {
                "error": "模型未返回有效内容，可能是模型名错误或图片被审核拒绝",
                "error_code": "EmptyResponse",
                "fallback": True,
                "message": f"模型 {settings.qwen_vl_model} 返回为空（finish_reason: {finish_reason}），请检查模型配置是否正确",
                **_get_mock_analysis(pet_name)
            }
        
        result_text = raw_content.strip()
        
        if result_text.startswith("```"):
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1])
        
        result = json.loads(result_text)
        result["success"] = True
        result["photos_analyzed"] = len(photos)
        
        return result
        
    except Exception as e:
        error_str = str(e)
        # 针对 IPInfringementSuspect 提供友好提示
        if "IPInfringementSuspect" in error_str:
            return {
                "error": "图片内容审核未通过，可能涉及版权保护内容，请更换图片后重试",
                "error_code": "IPInfringementSuspect",
                "fallback": True,
                "message": "您上传的图片未能通过内容审核，建议拍摄您自己的宠物照片再试",
                **_get_mock_analysis(pet_name)
            }
        # 针对内容安全审核不通过的其他情况
        if "DataInspectionFailed" in error_str or "content_filter" in error_str.lower():
            return {
                "error": "图片内容审核未通过，请更换图片后重试",
                "error_code": "ContentFilter",
                "fallback": True,
                "message": "图片未能通过内容安全审核，请确认图片内容后重试",
                **_get_mock_analysis(pet_name)
            }
        # 返回模拟数据作为 fallback
        return {
            "error": error_str,
            "fallback": True,
            **_get_mock_analysis(pet_name)
        }


def compare_pet_status(current_analysis: Dict, previous_analysis: Dict) -> Dict[str, Any]:
    """
    对比宠物状态变化
    """
    result = {
        "pet_name": current_analysis.get("pet_name", "宠物"),
        "comparison": {}
    }
    
    # 情绪变化
    curr_emotion = current_analysis.get("emotion", {}).get("primary", "")
    prev_emotion = previous_analysis.get("emotion", {}).get("primary", "")
    if curr_emotion != prev_emotion:
        result["comparison"]["emotion_change"] = f"{prev_emotion} → {curr_emotion}"
    
    # 健康评分变化
    curr_score = current_analysis.get("health", {}).get("score", 0)
    prev_score = previous_analysis.get("health", {}).get("score", 0)
    if curr_score != prev_score:
        diff = curr_score - prev_score
        result["comparison"]["health_trend"] = f"{'↑' if diff > 0 else '↓'}{abs(diff)} 分"
        result["comparison"]["health_score_change"] = diff
    
    # 活动水平变化
    curr_activity = current_analysis.get("activity", {}).get("level", "")
    prev_activity = previous_analysis.get("activity", {}).get("level", "")
    if curr_activity != prev_activity:
        result["comparison"]["activity_change"] = f"{prev_activity} → {curr_activity}"
    
    # 生成趋势总结
    if result["comparison"]:
        changes = list(result["comparison"].values())
        result["trend_summary"] = f"状态有变化：{', '.join(changes)}"
    else:
        result["trend_summary"] = "状态稳定，无明显变化"
    
    return result


def _get_mock_recognition() -> Dict[str, Any]:
    """生成模拟识别数据（fallback）"""
    return {
        "pet_type": "cat",
        "species_guess": "中华田园猫",
        "confidence": 0.6,
        "color": "未知（识别受限）",
        "size": "medium",
        "estimated_weight_kg": 4.0,
        "age_group": "adult",
        "personality": ["温顺", "好奇"],
        "health_notes": "请人工确认健康状况",
        "suggestions": "由于图片审核限制，建议您手动补充宠物信息",
        "is_mock": True
    }


def _get_mock_analysis(pet_name: str) -> Dict[str, Any]:
    """生成模拟分析数据（fallback）"""
    return {
        "pet_name": pet_name,
        "emotion": {
            "primary": "放松",
            "secondary": ["满足"],
            "emoji": "😌"
        },
        "activity": {
            "level": "正常",
            "description": "精神状态良好"
        },
        "health": {
            "coat": "光泽",
            "eyes": "明亮",
            "body": "正常",
            "score": 8,
            "warnings": []
        },
        "behavior_interpretation": f"{pet_name} 看起来很放松，环境适应良好",
        "suggestions": ["继续保持当前的照护方式"],
        "summary": f"{pet_name} 状态良好",
        "is_mock": True
    }


IMPL = {
    "recognize_pet_from_photo": recognize_pet_from_photo,
    "analyze_pet_photos": analyze_pet_photos,
    "compare_pet_status": compare_pet_status
}
