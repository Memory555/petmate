# -*- coding: utf-8 -*-
"""
数据库连接层 - 支持 SQLite (开发) 和 PostgreSQL (生产)
"""
import os
from contextlib import contextmanager
from typing import Optional, List, Dict, Any
import json

# 从环境变量判断使用哪种数据库
USE_POSTGRES = os.getenv("USE_POSTGRES", "false").lower() == "true"

if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row
    
    POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://petmate:petmate@localhost:5432/petmate")
    DB_PATH = None
else:
    import sqlite3
    DB_PATH = os.path.join(os.path.dirname(__file__), "petmate.db")
    POSTGRES_URL = None


@contextmanager
def get_db():
    """获取数据库连接"""
    if USE_POSTGRES:
        conn = psycopg.connect(POSTGRES_URL, row_factory=dict_row)
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
    
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def execute_query(query: str, params: tuple = None) -> List[Dict[str, Any]]:
    """执行查询并返回多行结果"""
    with get_db() as conn:
        cur = conn.cursor()
        if USE_POSTGRES:
            # PostgreSQL 使用 %s 占位符
            cur.execute(query, params)
        else:
            # SQLite 使用 ? 占位符
            cur.execute(query, params or ())
        results = cur.fetchall()
        return [dict(r) if not isinstance(r, dict) else r for r in results]


def execute_one(query: str, params: tuple = None) -> Optional[Dict[str, Any]]:
    """执行查询并返回单行结果"""
    with get_db() as conn:
        cur = conn.cursor()
        if USE_POSTGRES:
            cur.execute(query, params)
        else:
            cur.execute(query, params or ())
        r = cur.fetchone()
        return dict(r) if r and not isinstance(r, dict) else r


def execute_insert(query: str, params: tuple = None) -> bool:
    """执行插入操作"""
    with get_db() as conn:
        cur = conn.cursor()
        if USE_POSTGRES:
            cur.execute(query, params)
        else:
            cur.execute(query, params or ())
        return cur.rowcount > 0


def init_database():
    """初始化数据库（创建表结构）"""
    if USE_POSTGRES:
        # PostgreSQL 表结构由 init.sql 管理
        print("使用 PostgreSQL，表结构由 infra/postgres/init.sql 管理")
        return
    
    # SQLite 表结构
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 用户表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT,
                address TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 宠物表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pets (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                name TEXT NOT NULL,
                species TEXT NOT NULL,
                breed TEXT,
                weight_kg REAL,
                age_months INTEGER,
                gender TEXT,
                neutered INTEGER DEFAULT 0,
                vaccine_status TEXT DEFAULT '{}',
                temperament TEXT DEFAULT '[]',
                dietary_restrictions TEXT DEFAULT '[]',
                preferences TEXT DEFAULT '{}',
                photo_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # 保姆表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sitters (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT,
                photo_url TEXT,
                rating REAL DEFAULT 5.0,
                review_count INTEGER DEFAULT 0,
                experience_years INTEGER DEFAULT 0,
                certifications TEXT DEFAULT '[]',
                service_types TEXT DEFAULT '[]',
                accepts_pet_types TEXT DEFAULT '[]',
                max_weight_kg REAL,
                location TEXT DEFAULT '{}',
                price_per_visit REAL DEFAULT 80.0,
                night_fee REAL DEFAULT 50.0,
                holiday_fee REAL DEFAULT 100.0,
                bio TEXT,
                available INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # POI 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pois (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                pet_policy TEXT,
                size_limit_kg REAL,
                requires_cage INTEGER DEFAULT 0,
                has_pet_menu INTEGER DEFAULT 0,
                has_reservation INTEGER DEFAULT 1,
                pet_amenities TEXT DEFAULT '[]',
                rating REAL DEFAULT 4.0,
                price_level INTEGER,
                user_reviews_excerpt TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 上门服务订单表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS home_care_bookings (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                sitter_id TEXT NOT NULL,
                pet_ids TEXT NOT NULL,
                date_range_start TEXT,
                date_range_end TEXT,
                schedule TEXT NOT NULL,
                sop TEXT DEFAULT '{}',
                status TEXT DEFAULT 'pending',
                total_price REAL,
                visit_reports TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (sitter_id) REFERENCES sitters(id)
            )
        """)
        
        # 打车订单表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS taxi_orders (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                pet_id TEXT NOT NULL,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                distance_km REAL,
                fare REAL,
                car_type TEXT,
                driver_id TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (pet_id) REFERENCES pets(id)
            )
        """)
        
        # 商品订单表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                pet_id TEXT,
                order_type TEXT NOT NULL,
                items TEXT NOT NULL,
                total_price REAL,
                status TEXT DEFAULT 'pending',
                delivery_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (pet_id) REFERENCES pets(id)
            )
        """)
        
        # 会话表（增强版 - 支持会话持久化）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                messages TEXT DEFAULT '[]',
                current_task TEXT,
                context TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # 服务评价表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS service_ratings (
                id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                order_type TEXT NOT NULL,
                rating REAL NOT NULL,
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # 提醒记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                pet_id TEXT,
                reminder_type TEXT NOT NULL,
                content TEXT NOT NULL,
                is_urgent INTEGER DEFAULT 0,
                is_read INTEGER DEFAULT 0,
                trigger_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        conn.commit()
        print("SQLite 数据库表结构初始化完成")


if __name__ == "__main__":
    init_database()
    print("数据库初始化完成")
