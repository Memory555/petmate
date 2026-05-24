# -*- coding: utf-8 -*-
"""
启动 PetMate API 服务
"""
import os
import sys

# 确保工作目录正确
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

# 加载 .env 文件
from dotenv import load_dotenv

# 尝试多个路径加载配置
env_paths = [
    os.path.join(os.path.dirname(os.getcwd()), ".env"),  # petmate/.env
    os.path.join(os.path.dirname(os.path.dirname(os.getcwd())), ".env"),  # MeiTuanAI/.env (如果在根目录)
]

for env_path in env_paths:
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"✅ 已加载配置: {env_path}")
        break
else:
    # 尝试从环境变量直接获取
    api_key = os.getenv("DASHSCOPE_API_KEY", "")
    if api_key:
        print(f"✅ 已从环境变量加载 API Key")
    else:
        print(f"⚠️ 未找到配置文件，请确保 .env 文件存在")

import uvicorn
from main import app

if __name__ == "__main__":
    print("🚀 PetMate API 启动中...")
    print("📍 访问地址: http://localhost:8000")
    print("📍 API 文档: http://localhost:8000/docs")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000)
