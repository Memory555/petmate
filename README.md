# PetMate - AI 宠物管家 🐱🐶

> 美团 AI Hackathon 参赛项目 - 让养宠生活更轻松

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136%2B-green)](https://fastapi.tiangolo.com/)
[![Version](https://img.shields.io/badge/Version-2.1-orange)]()

---

## 🌟 项目亮点

### 核心价值
PetMate 是一个 AI 驱动的宠物生活服务平台，通过自然语言交互，一站式解决养宠用户的多样化需求。

### Wow 特性 ✨
- **📸 拍照识别填档案**：上传宠物照片，AI 自动识别品种、体型、性格，一键建立档案
- **🧠 AI 宠物状态解读**：分析上门照护照片，解读宠物情绪、健康迹象，追踪状态趋势
- **🎨 富卡片渲染**：8种精美 HTML 卡片（保姆列表、行程时间轴、订单确认、状态报告等）
- **📡 Agent 状态可视化**：实时展示 AI 思考过程和工具调用状态
- **👤 多用户支持**：8位演示用户，一键切换身份，动态加载宠物与提醒
- **🔔 主动提醒机制**：疫苗到期、库存不足、季节提醒自动推送
- **🌙 暗黑模式**：一键切换，适配夜间使用场景

### 核心场景
| 场景 | 描述 | 技术链路 |
|------|------|----------|
| 🏠 上门照护 | 用户出差/旅行，AI 匹配保姆，安排照护 | `list_pets` → `search_sitter` → `create_booking` |
| 🗺️ 人宠同行 | 带宠物出门，AI 规划宠物友好行程 | `search_poi` → `generate_itinerary` → `book_pet_taxi` |
| 🏥 医疗咨询 | 宠物不适，AI 初步分诊，推荐医院 | `ai_triage` → `emergency_hospital` |
| 🚕 宠物打车 | 带宠物出行，AI 匹配宠物友好司机 | `estimate_pet_ride` → `book_pet_ride` |
| 📦 订单管理 | 查看历史订单、评价服务 | `get_order_history` → `rate_service` |

---

## 🆕 v2.1 更新内容

| 改进项 | 说明 |
|--------|------|
| 多用户支持 | 8位演示用户，首次打开引导页选择身份，主界面一键切换 |
| 动态侧边栏 | 宠物列表根据当前用户动态加载，点击直接发起对话 |
| 大幅扩充模拟数据 | 用户8位、宠物22只、保姆15位、POI 40个、打车司机8位、美容店7家、用品28款 |
| 用户切换弹窗 | 右上角👤按钮，切换后自动清除旧会话、重新加载 |

---

## 🆕 v2.0 更新内容

### 高优先级优化 ✅

| 改进项 | 状态 | 说明 |
|--------|------|------|
| 富卡片渲染升级 | ✅ | 8种卡片：PlanCard/ItineraryCard/OrderCard/PetStatusCard/SitterListCard/RecognitionCard/TriageCard/OrderHistoryCard |
| Agent 状态可视化 | ✅ | SSE 推送工具调用中间状态 + 中文友好提示 + Spinner 动画 |
| 快捷回复气泡 | ✅ | 7个常用操作按钮 + 图片上传入口 |
| 视觉风格升级 | ✅ | 美团橙+宠物友好绿配色、暗黑模式、骨架屏、消息气泡优化 |

### 中优先级优化 ✅

| 改进项 | 状态 | 说明 |
|--------|------|------|
| 会话历史持久化 | ✅ | 双端持久化：前端 localStorage + 后端 sessions 表 |
| 订单历史查询 | ✅ | `get_order_history` + `rate_service` 工具 + 订单历史卡片 |
| 主动提醒机制 | ✅ | `check_pet_reminders` + 提醒 API + 侧边栏提醒区域 |

### 新增工具函数

| 工具 | Skill | 说明 |
|------|-------|------|
| `get_order_history` | order_history | 查询历史订单 |
| `rate_service` | order_history | 评价服务 |
| `check_pet_reminders` | order_history | 检查宠物提醒 |

### 新增 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/reminders` | GET | 获取宠物提醒 |
| `/api/orders` | GET | 查询历史订单 |
| `/api/orders/{id}/rate` | POST | 评价订单 |
| `/api/sessions` | POST | 创建会话 |
| `/api/sessions/{id}` | GET/PUT | 获取/更新会话 |

---

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                      用户界面层 v2.0                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Web Chat   │  │ Onboarding  │  │  富卡片 + 暗黑模式   │  │
│  │ (富卡片+SSE)│  │             │  │  + Agent状态可视化   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI 接口层 v2.0                        │
│  /api/chat  /api/chat/stream  /api/vision/*  /api/pets/*   │
│  /api/sessions/*  /api/reminders  /api/orders/*             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Agent 主控层 v2.0                           │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Function Calling Loop (max_iter=15)                │    │
│  │  + Agent 状态可视化 + 卡片类型检测 + SSE 事件推送     │    │
│  │  Qwen-3.6-Plus (LLM) + Qwen-VL-2.0-Pro (VLM)       │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Skills 工具层 (29 工具)                    │
├──────────────┬──────────────┬──────────────┬───────────────┤
│ pet_profile  │  home_care   │    poi       │  co_travel    │
│ (2 工具)     │  (4 工具)    │  (3 工具)    │  (3 工具)     │
├──────────────┼──────────────┼──────────────┼───────────────┤
│ pet_taxi     │  supplies    │  grooming    │  medical      │
│ (2 工具)     │  (2 工具)    │  (2 工具)    │  (3 工具)     │
├──────────────┼──────────────┼──────────────┼───────────────┤
│ pet_vision   │  order_history (v2.0)       │               │
│ (3 工具)     │  (3 工具)                   │               │
└──────────────┴──────────────────────────────┴───────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    数据层 v2.0                                │
│         SQLite (开发) / PostgreSQL (生产)                   │
│   pets / sitters / pois / bookings / orders / sessions      │
│   service_ratings / reminders (v2.0 新增)                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone https://github.com/xxx/petmate.git
cd petmate

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API Key

创建 `.env` 文件（可参考 `.env.example`）：

```env
# DashScope API (通义千问)
DASHSCOPE_API_KEY=your-api-key-here
QWEN_MODEL=qwen3.6-plus
QWEN_VL_MODEL=qwen-image-2.0-pro
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# 数据库 (可选，默认使用 SQLite)
POSTGRES_URL=postgresql://petmate:petmate@localhost:5432/petmate
```

### 3. 初始化数据库

```bash
cd mock_data
python seed.py
```

### 4. 启动服务

```bash
cd apps/api
python start_server.py
```

访问：
- 🌐 **Web 界面**：http://localhost:8000
- 📱 **引导页面**：http://localhost:8000/onboarding
- 📖 **API 文档**：http://localhost:8000/docs

---

## 📦 Skills 功能矩阵

| Skill | 工具数 | 功能描述 |
|-------|--------|----------|
| `pet_profile` | 2 | 宠物档案管理：查询、列表 |
| `home_care` | 4 | 上门照护：搜索保姆、预约、报告 |
| `pet_friendly_poi` | 3 | 宠物友好地点：搜索、详情、可用性 |
| `co_travel_planner` | 3 | 行程规划：生成、优化、打车预约 |
| `pet_taxi` | 2 | 宠物打车：估价、预约 |
| `pet_supplies_order` | 2 | 用品订购：搜索、库存检查 |
| `pet_grooming_book` | 2 | 美容预约：搜索店铺、预约 |
| `pet_medical_consult` | 3 | 医疗咨询：分诊、预约、急诊 |
| `pet_vision` | 3 | 视觉识别：拍照识别、状态分析、对比 |
| `order_history` | 3 | 🆕 订单与提醒：历史订单、评价、提醒 |
| **总计** | **29** | |

---

## 🎯 典型对话示例

### 场景 A：出差找保姆（v2.0 富卡片体验）

```
用户: 我要出差3天，从5月20日到5月22日，帮我找个保姆照顾我的宠物

CatPaw: 🐾 正在查询宠物列表...
        🔍 正在搜索可用保姆...
        
        好的！我来帮您安排。找到以下推荐保姆：
        [保姆列表富卡片]
        ┌──────────────────────────────┐
        │ 👩 王阿姨   ⭐4.9  5年经验  │
        │ ¥80/次  [选择]              │
        │ 👩 刘姐   ⭐4.9  10年经验   │
        │ ¥150/次 [选择]              │
        └──────────────────────────────┘

用户: 就选王阿姨吧

CatPaw: 📝 正在创建预约订单...
        
        ✅ 已为您创建预约！
        [订单确认富卡片]
        ┌──────────────────────────────┐
        │ ✅ 预约确认                   │
        │ 👩 王阿姨 ⭐专业保姆          │
        │ 📅 5月20日 至 5月22日        │
        │ 🐾 柴米、旺财                │
        │ 💰 总计 ¥640                 │
        │ [修改] [确认支付]             │
        └──────────────────────────────┘
```

### 场景 B：人宠同行（v2.0 时间轴卡片）

```
用户: 下午2点到6点，带旺财去望京玩，帮我规划行程

CatPaw: 📅 正在规划行程...
        
        好的！为旺财规划了望京半日游：
        [行程时间轴富卡片]
        ┌──────────────────────────────┐
        │ 📅 行程规划                   │
        │ ● 14:00 户外活动             │
        │   📍 望京SOHO宠物公园        │
        │   🐾 注意旺财活动量，及时补水 │
        │ ● 15:00 用餐休息             │
        │   📍 必胜客(望京新荟城店)     │
        │   🐾 选择外摆区，给宠物准备饮水│
        │ ──────────────────────────── │
        │ 240分钟    ¥150    2个活动   │
        │ [🚕 打车] [确认行程]         │
        └──────────────────────────────┘
```

---

## 📁 项目结构

```
petmate/
├── apps/api/
│   ├── agent/
│   │   └── main_agent.py      # Agent 主控逻辑 (v2.0 +状态可视化+卡片检测)
│   ├── skills/
│   │   ├── pet_profile.py     # 宠物档案
│   │   ├── home_care.py       # 上门照护
│   │   ├── pet_friendly_poi.py# 宠物友好地点
│   │   ├── co_travel_planner.py# 行程规划
│   │   ├── pet_taxi.py        # 宠物打车
│   │   ├── pet_supplies_order.py# 用品订购
│   │   ├── pet_grooming_book.py# 美容预约
│   │   ├── pet_medical_consult.py# 医疗咨询
│   │   ├── pet_vision.py      # 视觉识别 (Wow特性)
│   │   └── order_history.py   # 🆕 订单历史+评价+提醒
│   ├── static/
│   │   ├── index.html         # 主聊天界面 (v2.1 多用户+模块化)
│   │   ├── style.css          # 🆕 样式表 (暗黑模式+CSS变量)
│   │   ├── app.js             # 🆕 前端逻辑 (富卡片+会话持久化+多用户)
│   │   ├── onboarding.html    # 首次引导 (v2.1 8用户选择)
│   │   └── marked.min.js      # Markdown 渲染库
│   ├── main.py                # FastAPI 入口 (v2.0 +提醒+订单+会话API)
│   ├── database.py            # 数据库层 (v2.0 +评价表+提醒表)
│   ├── config.py              # 配置管理
│   ├── start_server.py        # 启动脚本
│   ├── test_skills.py         # Skills 单元测试
│   ├── test_api.py            # API 接口测试
│   └── test_e2e.py            # 端到端场景测试
├── infra/
│   ├── postgres/init.sql      # 数据库 Schema
│   └── docker-compose.yml     # Docker 配置
├── mock_data/
│   └── seed.py                # 种子数据生成 (v2.1 8用户+22宠物)
├── init_db.py                 # 数据库初始化 (旧版，推荐用 seed.py)
├── .env                       # 配置文件
├── .env.example               # 配置示例
├── requirements.txt           # Python 依赖
├── TODO.md                    # 开发进度
└── README.md                  # 本文档
```

---

## 🧪 测试

```bash
# Skills 单元测试
python test_skills.py

# API 接口测试
python test_api.py

# 端到端场景测试
python test_e2e.py
```

---

## 🔮 未来规划

- [ ] MCP 协议重构（Skills → MCP Server）
- [ ] LangGraph 状态机替代 for 循环
- [ ] 地图集成（高德 JS SDK）
- [ ] B 端保姆界面
- [ ] 服务数据飞轮（上门报告 → 档案回灌）
- [ ] 语音输入支持（Web Speech API）
- [ ] 微信小程序端

---

## 👥 团队

美团 AI Hackathon 参赛作品

---

## 📄 License

MIT License
