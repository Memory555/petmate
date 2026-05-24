# -*- coding: utf-8 -*-
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'apps', 'api', 'petmate.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Create tables
    cur.execute('CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, name TEXT, phone TEXT, address TEXT, location TEXT)')
    cur.execute('CREATE TABLE IF NOT EXISTS pets (id TEXT PRIMARY KEY, user_id TEXT, name TEXT, species TEXT, breed TEXT, weight_kg REAL, age_months INTEGER, gender TEXT, neutered INTEGER DEFAULT 0, vaccine_status TEXT DEFAULT "{}", temperament TEXT DEFAULT "[]", dietary_restrictions TEXT DEFAULT "[]", preferences TEXT DEFAULT "{}", photo_url TEXT)')
    cur.execute('CREATE TABLE IF NOT EXISTS sitters (id TEXT PRIMARY KEY, name TEXT, phone TEXT, photo_url TEXT, rating REAL DEFAULT 5.0, review_count INTEGER DEFAULT 0, experience_years INTEGER DEFAULT 0, certifications TEXT DEFAULT "[]", service_types TEXT DEFAULT "[]", accepts_pet_types TEXT DEFAULT "[]", max_weight_kg REAL, location TEXT DEFAULT "{}", price_per_visit REAL DEFAULT 80.0, night_fee REAL DEFAULT 50.0, holiday_fee REAL DEFAULT 100.0, bio TEXT)')
    cur.execute('CREATE TABLE IF NOT EXISTS pois (id TEXT PRIMARY KEY, name TEXT, category TEXT, location TEXT, pet_policy TEXT, size_limit_kg REAL, requires_cage INTEGER DEFAULT 0, has_pet_menu INTEGER DEFAULT 0, has_reservation INTEGER DEFAULT 1, pet_amenities TEXT DEFAULT "[]", rating REAL DEFAULT 4.0, price_level INTEGER DEFAULT 2)')
    
    # Insert mock data
    cur.execute('INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, ?)', ('00000000-0000-0000-0000-000000000001', '测试用户', '13800138000', '北京市朝阳区望京街道', '{"lat": 39.99, "lng": 116.48}'))
    cur.execute('INSERT OR IGNORE INTO pets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('10000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000001', '柴米', 'cat', '英国短毛猫', 4.5, 48, 'female', 1, '{"rabies": "2024-01-15"}', '["温顺", "安静"]', '[]', '{"food_brand": "皇家"}', 'https://placekitten.com/400/400'))
    cur.execute('INSERT OR IGNORE INTO pets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('10000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000001', '旺财', 'dog', '柯基', 12.5, 72, 'male', 1, '{"rabies": "2024-03-10"}', '["活泼", "友好"]', '["牛肉过敏"]', '{"food_brand": "渴望"}', 'https://placedog.net/400/400'))
    cur.execute('INSERT OR IGNORE INTO sitters VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('20000000-0000-0000-0000-000000000001', '王阿姨', '13900139001', 'https://i.pravatar.cc/150?img=1', 4.9, 156, 5, '["宠物护理师", "急救证书"]', '["feed", "walk", "play", "clean"]', '["cat", "dog"]', 20.0, '{"lat": 39.99}', 80.0, 50.0, 100.0, '5年宠物护理经验'))
    cur.execute('INSERT OR IGNORE INTO sitters VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('20000000-0000-0000-0000-000000000002', '小李', '13900139002', 'https://i.pravatar.cc/150?img=2', 4.8, 89, 3, '["宠物医疗助理"]', '["feed", "walk", "medical"]', '["cat", "dog"]', 40.0, '{"lat": 39.98}', 100.0, 80.0, 150.0, '宠物医疗专业毕业'))
    cur.execute('INSERT OR IGNORE INTO pois VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('30000000-0000-0000-0000-000000000001', '必胜客(望京新荟城店)', 'restaurant', '{"address": "望京西路"}', 'outdoor', 15.0, 0, 0, 1, '["water_bowl"]', 4.3, 2))
    cur.execute('INSERT OR IGNORE INTO pois VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('30000000-0000-0000-0000-000000000002', '星巴克臻选(望京店)', 'cafe', '{"address": "望京SOHO"}', 'outdoor', 10.0, 0, 0, 0, '[]', 4.5, 3))
    cur.execute('INSERT OR IGNORE INTO pois VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', ('30000000-0000-0000-0000-000000000003', '朝阳公园', 'park', '{"address": "朝阳公园南路"}', 'free', None, 0, 0, 0, '[]', 4.6, 1))
    
    conn.commit()
    conn.close()
    print('Database initialized with mock data')

if __name__ == '__main__':
    init_db()
