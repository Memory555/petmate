# -*- coding: utf-8 -*-
"""
PetMate FastAPI 主应用 - 支持 SSE 流式输出、会话持久化、主动提醒
"""
import json
import os
import uuid
import base64
from typing import List, Optional, AsyncGenerator
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(
    title="PetMate API",
    description="美团宠物专栏 AI Agent 平台",
    version="2.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = "00000000-0000-0000-0000-000000000001"
    session_id: Optional[str] = None
    history: Optional[List[dict]] = None


# ===== 页面路由 =====

@app.get("/")
async def root():
    """返回 Web 界面"""
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"status": "ok", "message": "PetMate API is running", "version": "2.0.0"}


@app.get("/onboarding")
async def onboarding():
    """返回首次引导页面"""
    onboarding_path = os.path.join(static_dir, "onboarding.html")
    if os.path.exists(onboarding_path):
        return FileResponse(onboarding_path)
    return await root()


# ===== API 路由 =====

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "services": {
            "api": "ok",
            "agent": "ok",
            "session": "ok",
            "reminders": "ok"
        }
    }


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """聊天接口（非流式）- 返回包含卡片数据的完整响应"""
    from agent.main_agent import run_agent
    
    try:
        result = run_agent(
            user_message=request.message,
            conversation_history=request.history,
            user_id=request.user_id,
            session_id=request.session_id
        )
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """聊天接口（SSE 流式）- 推送 Agent 状态和工具调用中间状态"""
    from agent.main_agent import run_agent_stream
    
    async def generate() -> AsyncGenerator[str, None]:
        try:
            for chunk in run_agent_stream(
                user_message=request.message,
                conversation_history=request.history,
                user_id=request.user_id,
                session_id=request.session_id
            ):
                yield chunk
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


# ===== 会话管理 API =====

@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """获取会话信息（含历史消息）"""
    from database import execute_one
    try:
        session = execute_one("SELECT * FROM sessions WHERE id = ?", (session_id,))
        if session:
            messages = session.get("messages", "[]")
            if isinstance(messages, str):
                try:
                    messages = json.loads(messages)
                except:
                    messages = []
            return {
                "session_id": session_id,
                "messages": messages,
                "context": session.get("context", "{}"),
                "created_at": str(session.get("created_at", ""))
            }
        return {"session_id": session_id, "messages": []}
    except Exception:
        return {"session_id": session_id, "messages": []}


@app.post("/api/sessions")
async def create_session(user_id: str = "00000000-0000-0000-0000-000000000001"):
    """创建新会话"""
    from database import execute_insert
    session_id = f"sess_{uuid.uuid4().hex[:12]}"
    try:
        execute_insert(
            "INSERT INTO sessions (id, user_id, messages, context) VALUES (?, ?, ?, ?)",
            (session_id, user_id, "[]", "{}")
        )
    except:
        pass
    return {"session_id": session_id, "status": "created"}


@app.put("/api/sessions/{session_id}")
async def update_session(session_id: str, messages: List[dict], context: dict = None):
    """更新会话消息"""
    from database import execute_insert
    try:
        messages_json = json.dumps(messages, ensure_ascii=False)
        context_json = json.dumps(context or {}, ensure_ascii=False)
        execute_insert(
            "UPDATE sessions SET messages = ?, context = ? WHERE id = ?",
            (messages_json, context_json, session_id)
        )
        return {"status": "updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===== 提醒 API =====

@app.get("/api/reminders")
async def get_reminders(user_id: str = Query(default="00000000-0000-0000-0000-000000000001")):
    """获取用户的宠物提醒"""
    from skills.order_history import check_pet_reminders
    try:
        result = check_pet_reminders(user_id)
        return result
    except Exception as e:
        # Fallback
        return {
            "reminders": [
                {"icon": "💉", "text": "柴米的狂犬疫苗已过期，建议尽快补种", "urgent": True, "type": "vaccine"},
                {"icon": "🛒", "text": "猫粮库存可能不足，建议补货", "urgent": False, "type": "supply"},
                {"icon": "☀️", "text": "夏季防暑提醒：注意宠物避暑降温", "urgent": False, "type": "seasonal"}
            ],
            "total": 3,
            "urgent_count": 1
        }


# ===== 宠物 API =====

@app.get("/api/pets")
async def get_pets_query(user_id: str = Query(default="00000000-0000-0000-0000-000000000001")):
    """获取用户所有宠物（查询参数版本）"""
    from skills.pet_profile import list_pets
    try:
        pets = list_pets(user_id)
        return {"pets": pets, "count": len(pets)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/pets/{user_id}")
async def get_pets(user_id: str):
    """获取用户所有宠物（路径参数版本）"""
    from skills.pet_profile import list_pets
    try:
        pets = list_pets(user_id)
        return {"pets": pets, "count": len(pets)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/pets/{user_id}/{pet_name}")
async def get_pet_detail(user_id: str, pet_name: str):
    """获取宠物详情"""
    from skills.pet_profile import get_pet
    try:
        pet = get_pet(pet_name, user_id)
        if "error" in pet:
            raise HTTPException(status_code=404, detail=pet["error"])
        return pet
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===== 视觉识别 API =====

@app.post("/api/vision/recognize")
async def recognize_pet(file: UploadFile = File(...)):
    """识别宠物照片"""
    try:
        # 限制图片大小（5MB）
        contents = await file.read()
        if len(contents) > 5 * 1024 * 1024:
            return {
                "error": "图片文件过大，请上传小于 5MB 的图片",
                "error_code": "FileTooLarge",
                "message": "建议压缩图片后重新上传"
            }
        
        image_base64 = base64.b64encode(contents).decode('utf-8')
        
        from skills.pet_vision import recognize_pet_from_photo
        result = recognize_pet_from_photo(image_base64=image_base64)
        
        return result
    except Exception as e:
        # 返回友好 JSON 而非抛出 500，让前端能正常解析
        return {
            "error": "图片识别服务暂时不可用，请稍后重试",
            "error_code": "ServiceError",
            "message": str(e)
        }


@app.post("/api/vision/analyze")
async def analyze_pet(files: List[UploadFile] = File(...), pet_name: str = "宠物", context: str = ""):
    """分析宠物状态"""
    try:
        photos = []
        for file in files[:4]:
            contents = await file.read()
            if len(contents) > 5 * 1024 * 1024:
                return {
                    "error": "图片文件过大，请上传小于 5MB 的图片",
                    "error_code": "FileTooLarge",
                    "message": "建议压缩图片后重新上传"
                }
            photos.append(base64.b64encode(contents).decode('utf-8'))
        
        from skills.pet_vision import analyze_pet_photos
        result = analyze_pet_photos(photos, pet_name, context)
        
        return result
    except Exception as e:
        # 返回友好 JSON 而非抛出 500，让前端能正常解析
        return {
            "error": "图片分析服务暂时不可用，请稍后重试",
            "error_code": "ServiceError",
            "message": str(e)
        }


# ===== 订单历史 API =====

@app.get("/api/orders")
async def get_orders(user_id: str = Query(default="00000000-0000-0000-0000-000000000001"),
                     order_type: str = None, status: str = None, limit: int = 10):
    """获取历史订单"""
    from skills.order_history import get_order_history
    try:
        result = get_order_history(user_id, order_type, status, limit)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/orders/{order_id}/rate")
async def rate_order(order_id: str, rating: float, comment: str = None, order_type: str = "home_care"):
    """评价订单"""
    from skills.order_history import rate_service
    try:
        result = rate_service(order_id, rating, comment, order_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
