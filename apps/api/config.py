# -*- coding: utf-8 -*-
"""
配置管理
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基础配置
    app_name: str = "PetMate"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # 数据库配置
    database_url: Optional[str] = None
    use_postgres: bool = False
    
    # Qwen API 配置
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_model: str = "qwen-plus"
    qwen_vl_model: str = "qwen-vl-plus"
    
    # 美团 API 配置（Mock）
    meituan_api_key: str = ""
    meituan_base_url: str = "https://api.meituan.com"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 从环境变量读取
        self.dashscope_api_key = os.getenv("DASHSCOPE_API_KEY", "")
        self.use_postgres = os.getenv("USE_POSTGRES", "false").lower() == "true"
        self.database_url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")


# 全局配置实例
settings = Settings()
