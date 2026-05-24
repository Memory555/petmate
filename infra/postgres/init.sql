-- PetMate 数据库初始化脚本
-- 创建时间: 2025-05-11

-- 启用 UUID 扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    location JSONB,  -- {lat, lng}
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 宠物档案表
CREATE TABLE pets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    species TEXT NOT NULL CHECK (species IN ('cat', 'dog', 'other')),
    breed TEXT,
    weight_kg DECIMAL(5,2),
    age_months INT,
    gender TEXT CHECK (gender IN ('male', 'female', 'unknown')),
    neutered BOOLEAN DEFAULT FALSE,
    vaccine_status JSONB DEFAULT '{}',  -- {rabies: date, distemper: date, ...}
    temperament TEXT[] DEFAULT '{}',
    dietary_restrictions TEXT[] DEFAULT '{}',
    preferences JSONB DEFAULT '{}',  -- 从订单回灌的偏好
    photo_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 上门保姆表
CREATE TABLE sitters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    phone TEXT,
    photo_url TEXT,
    rating DECIMAL(3,2) DEFAULT 5.0,
    review_count INT DEFAULT 0,
    experience_years INT DEFAULT 0,
    certifications TEXT[] DEFAULT '{}',  -- ['宠物医疗', '行为训练', '急救证书']
    service_types TEXT[] DEFAULT '{}',   -- ['feed', 'walk', 'play', 'clean', 'medical']
    accepts_pet_types TEXT[] DEFAULT '{}',  -- ['cat', 'dog', 'small', 'medium', 'large']
    max_weight_kg DECIMAL(5,2),
    location JSONB DEFAULT '{}',  -- {lat, lng, address}
    price_per_visit DECIMAL(8,2) DEFAULT 80.0,
    night_fee DECIMAL(8,2) DEFAULT 50.0,
    holiday_fee DECIMAL(8,2) DEFAULT 100.0,
    bio TEXT,
    reviews JSONB[] DEFAULT '{}',
    available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 宠物友好 POI 表
CREATE TABLE pois (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('restaurant', 'cafe', 'park', 'mall', 'hotel', 'hospital')),
    location JSONB NOT NULL,  -- {lat, lng, address}
    pet_policy TEXT CHECK (pet_policy IN ('free', 'outdoor', 'no_ground', 'cage_required')),
    size_limit_kg DECIMAL(5,2),
    requires_cage BOOLEAN DEFAULT FALSE,
    has_pet_menu BOOLEAN DEFAULT FALSE,
    has_reservation BOOLEAN DEFAULT TRUE,
    pet_amenities TEXT[] DEFAULT '{}',  -- ['water_bowl', 'pet_bed', 'play_area']
    rating DECIMAL(3,2) DEFAULT 4.0,
    price_level INT CHECK (price_level BETWEEN 1 AND 4),
    photo_urls TEXT[] DEFAULT '{}',
    user_reviews_excerpt TEXT,
    opening_hours JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 上门服务订单表
CREATE TABLE home_care_bookings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    sitter_id UUID REFERENCES sitters(id),
    pet_ids UUID[] NOT NULL,
    date_range DATERANGE NOT NULL,
    schedule JSONB NOT NULL,  -- [{date, time, services: [], notes}]
    sop JSONB DEFAULT '{}',   -- 喂养指南、注意事项
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'in_progress', 'completed', 'cancelled')),
    total_price DECIMAL(10,2),
    visit_reports JSONB[] DEFAULT '{}',  -- [{time, photos: [], notes, pet_status, ai_summary}]
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 打车订单表
CREATE TABLE taxi_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    pet_id UUID REFERENCES pets(id),
    origin JSONB NOT NULL,  -- {lat, lng, address}
    destination JSONB NOT NULL,
    distance_km DECIMAL(6,2),
    fare DECIMAL(8,2),
    car_type TEXT,
    driver_id TEXT,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'in_progress', 'completed', 'cancelled')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 商品订单表
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    pet_id UUID REFERENCES pets(id),
    order_type TEXT NOT NULL CHECK (order_type IN ('supplies', 'grooming', 'medical')),
    items JSONB NOT NULL,
    total_price DECIMAL(10,2),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled')),
    delivery_address TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 会话表
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    messages JSONB[] DEFAULT '{}',
    current_task JSONB,
    context JSONB DEFAULT '{}',  -- 当前上下文信息
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 创建索引
CREATE INDEX idx_pets_user_id ON pets(user_id);
CREATE INDEX idx_sitters_location ON sitters USING GIN(location);
CREATE INDEX idx_pois_location ON pois USING GIN(location);
CREATE INDEX idx_pois_category ON pois(category);
CREATE INDEX idx_bookings_user_id ON home_care_bookings(user_id);
CREATE INDEX idx_bookings_sitter_id ON home_care_bookings(sitter_id);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);

-- 插入默认用户（测试用）
INSERT INTO users (id, name, phone, address, location) VALUES
    ('00000000-0000-0000-0000-000000000001', '测试用户', '13800138000', '北京市朝阳区望京街道', '{"lat": 39.99, "lng": 116.48}');

COMMENT ON TABLE users IS '用户表';
COMMENT ON TABLE pets IS '宠物档案表';
COMMENT ON TABLE sitters IS '上门保姆表';
COMMENT ON TABLE pois IS '宠物友好POI表';
COMMENT ON TABLE home_care_bookings IS '上门服务订单表';
COMMENT ON TABLE sessions IS 'Agent会话表';
