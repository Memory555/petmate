# PetMate 设计文档 v2.0

> 更新日期：2026-05-16 | 版本：v2.0 — 基于项目评估的中高优先级优化完成

## 1. 系统架构图

```
┌────────────────────────────────────────────────────────────────────────────┐
│                              PetMate 系统架构 v2.0                         │
└────────────────────────────────────────────────────────────────────────────┘

                                ┌──────────────┐
                                │   用户终端    │
                                │  Web/Mobile  │
                                │ (富卡片+暗黑) │
                                └──────┬───────┘
                                       │ HTTP/SSE
                                       ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                            FastAPI 服务层 v2.0                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ /api/chat│  │ /api/    │  │ /api/    │  │ /api/    │  │ /api/    │    │
│  │ +stream  │  │  pets/*  │  │ vision/* │  │ sessions │  │reminders │    │
│  │+卡片数据 │  │          │  │          │  │ (持久化) │  │ (主动)   │    │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘    │
│       │             │             │             │              │          │
│  ┌────┴─────────────┴─────────────┴─────────────┴──────────────┴────┐    │
│  │                 SSE Agent 状态推送                                  │    │
│  │  event: agent_status → "🔍 正在搜索保姆..."                       │    │
│  │  event: tool_result  → 卡片类型 + 卡片数据                         │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└───────┼─────────────┼─────────────┼─────────────┼─────────────┼───────────┘
        └─────────────┴─────────────┴─────────────┴─────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                           Agent 主控模块 v2.0                              │
│  ┌────────────────────────────────────────────────────────────────────┐   │
│  │              Function Calling 循环 (max_iter=15)                    │   │
│  │  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    │   │
│  │  │ 用户消息 │ -> │  LLM     │ -> │ 工具调用 │ -> │ 结果整合 │    │   │
│  │  └──────────┘    └──────────┘    └──────────┘    └──────────┘    │   │
│  │                        │                              │          │   │
│  │      ┌─────────────────┴──────────────┐               │          │   │
│  │      │  Agent 状态可视化               │               │          │   │
│  │      │  · 工具调用中文提示映射          │               │          │   │
│  │      │  · 卡片类型自动检测             │               │          │   │
│  │      │  · SSE 事件流推送              │               │          │   │
│  │      └────────────────────────────────┘               │          │   │
│  └────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                        Skills 工具层 (29 个工具)                           │
├────────────────┬────────────────┬────────────────┬────────────────────────┤
│                │                │                │                        │
│  🐾 宠物档案   │  🏠 上门照护   │  🗺️ POI推荐   │  📅 行程规划           │
│  ────────────  │  ────────────  │  ────────────  │  ────────────          │
│  get_pet       │  search_sitter │  search_poi    │  generate_itinerary    │
│  list_pets     │  get_sitter_   │  get_poi_detail│  optimize_route        │
│                │    profile     │  check_        │  book_pet_taxi         │
│                │  create_booking│    availability│                        │
│                │  get_booking_  │                │                        │
│                │    report      │                │                        │
│                │                │                │                        │
├────────────────┼────────────────┼────────────────┼────────────────────────┤
│                │                │                │                        │
│  🚕 宠物打车   │  🛒 用品订购   │  ✂️ 美容预约   │  🏥 医疗咨询           │
│  ────────────  │  ────────────  │  ────────────  │  ────────────          │
│  estimate_     │  search_       │  search_       │  ai_triage             │
│    pet_ride    │    supplies    │    grooming    │  book_consultation     │
│  book_pet_ride │  check_        │  book_grooming │  emergency_hospital    │
│                │    inventory   │                │                        │
│                │                │                │                        │
├────────────────┼────────────────┴────────────────┼────────────────────────┤
│                │                                   │                        │
│  📸 视觉识别   │  📦 订单与提醒 (v2.0 新增)       │                        │
│  ────────────  │  ───────────────────────────────  │                        │
│  recognize_    │  get_order_history                │                        │
│    pet_from_   │  rate_service                     │                        │
│    photo       │  check_pet_reminders              │                        │
│  analyze_pet_  │                                   │                        │
│    photos      │                                   │                        │
│  compare_pet_  │                                   │                        │
│    status      │                                   │                        │
└────────────────┴───────────────────────────────────┴────────────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                            数据存储层 v2.0                                  │
│  ┌─────────────────────────┐    ┌─────────────────────────┐               │
│  │   SQLite (开发环境)     │    │  PostgreSQL (生产环境)  │               │
│  │   petmate.db           │    │  + Redis (缓存)         │               │
│  └─────────────────────────┘    └─────────────────────────┘               │
│                                                                            │
│  表结构:                                                                   │
│  ├── users            用户表                                              │
│  ├── pets             宠物档案表                                          │
│  ├── sitters          保姆信息表                                          │
│  ├── pois             宠物友好地点表                                      │
│  ├── bookings         预约订单表                                          │
│  ├── orders           商品订单表                                          │
│  ├── sessions         会话记录表 (v2.0 增强：持久化)                       │
│  ├── service_ratings  服务评价表 (v2.0 新增)                              │
│  └── reminders        提醒记录表 (v2.0 新增)                              │
└────────────────────────────────────────────────────────────────────────────┘
```

## 2. v2.0 核心改进

### 2.1 富卡片渲染系统

前端根据 Agent 返回的 `card_type` 和 `card_data` 自动渲染富卡片 HTML 组件：

| 卡片类型 | 渲染器 | 对应工具 |
|---------|--------|---------|
| `sitter_list` | 保姆列表卡片 | search_sitter |
| `itinerary` | 行程时间轴卡片 | generate_itinerary |
| `order` | 订单确认卡片 | create_booking, book_pet_ride, book_grooming |
| `pet_status` | 宠物状态报告卡片 | get_booking_report, analyze_pet_photos |
| `recognition` | AI识别结果卡片 | recognize_pet_from_photo |
| `triage` | 分诊结果卡片 | ai_triage |
| `order_history` | 历史订单列表卡片 | get_order_history |
| `plan` | 服务计划步骤卡片 | 复杂任务步骤展示 |

### 2.2 Agent 状态可视化

SSE 流式输出支持以下事件类型：

```
event: session     → 会话ID分配
event: agent_status → Agent 思考/工具调用状态（中文友好提示）
event: tool_result  → 工具调用结果 + 卡片数据
event: text         → 最终回复文本（逐字流式）
event: card         → 卡片数据推送
event: done         → 完成信号
event: error        → 错误信息
```

工具调用状态映射示例：
- `search_sitter` → "🔍 正在搜索可用保姆..."
- `generate_itinerary` → "📅 正在规划行程..."
- `ai_triage` → "🏥 正在进行 AI 分诊..."

### 2.3 会话持久化

双端持久化策略：
- **前端**：localStorage 存储最近50条对话，页面刷新后自动恢复
- **后端**：sessions 表存储完整对话历史，支持跨设备恢复

### 2.4 主动提醒机制

- **提醒 API**：`GET /api/reminders?user_id=xxx`
- **提醒来源**：疫苗到期检测、库存不足检测、季节性提醒、驱虫周期提醒
- **前端展示**：侧边栏底部提醒区域，紧急提醒红色高亮

### 2.5 视觉升级

| 特性 | 实现 |
|------|------|
| 配色方案 | 美团橙(#FF6600) + 宠物友好绿(#4CAF50) + CSS变量 |
| 暗黑模式 | CSS变量切换 + localStorage持久化 |
| 骨架屏 | 思考中显示跳动的圆点动画 |
| Agent状态 | Spinner + 中文状态文字 + 脉冲动画 |
| 消息气泡 | 用户右侧橙色渐变，AI左侧白底+淡橙边框 |
| 快捷回复 | 7个常用操作按钮，圆角胶囊样式 |
| 图片上传 | Header相机按钮 + 文件选择 + 拖拽 |

## 3. 核心流程图

### 场景 A：上门照护流程（v2.0 增强版）

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  用户   │───>│  Agent  │───>│list_pets│───>│search_  │───>│get_sitter│
│"出差3天"│    │  解析   │    │         │    │ sitter  │    │ _profile │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
     │              │              │              │               │
     │              │         [SSE: 🐾查询]  [SSE: 🔍搜索]   [SSE: 👩‍💼详情]
     │              │              │              │               │
                                                                   ▼
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  完成   │<───│  渲染   │<───│  卡片   │<───│  计算   │<───│  创建   │
│  订单   │    │OrderCard│    │数据推送 │    │  费用   │    │  预约   │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
                    │
              [SSE: ✅订单确认卡片]
```

### 场景 B：人宠同行规划（v2.0 增强版）

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  用户   │───>│  Agent  │───>│ get_pet │───>│search_  │───>│generate_ │
│"规划行程"│    │  解析   │    │         │    │  poi    │    │itinerary│
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
     │              │              │              │               │
     │              │         [SSE: 📋查看] [SSE: 🗺️搜索]  [SSE: 📅规划]
     │              │              │              │               │
                                                                   ▼
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  完成   │<───│  渲染   │<───│Itinerary│<───│optimize │
│  行程   │    │  Card   │    │  Card   │    │ _route  │
└─────────┘    └─────────┘    └─────────┘    └─────────┘
                    │
           [SSE: 📅行程时间轴卡片]
```

## 4. Skill 详细设计

### 4.1 宠物档案 (pet_profile)

| 函数 | 输入 | 输出 | 描述 |
|------|------|------|------|
| `get_pet` | pet_name, user_id | Pet对象 | 按名字查询宠物详情 |
| `list_pets` | user_id | [Pet] | 列出用户所有宠物 |

### 4.2 上门照护 (home_care)

| 函数 | 输入 | 输出 | 描述 |
|------|------|------|------|
| `search_sitter` | dates, location, species | [Sitter] | 搜索可用保姆 |
| `get_sitter_profile` | sitter_id | Sitter详情 | 获取保姆完整资料 |
| `create_booking` | sitter_id, pets, dates | Booking | 创建预约订单 |
| `get_booking_report` | booking_id | Report | 获取照护报告 |

### 4.3 视觉识别 (pet_vision) - Wow 特性

| 函数 | 输入 | 输出 | 描述 |
|------|------|------|------|
| `recognize_pet_from_photo` | image | PetInfo | 识别宠物品种/体型 |
| `analyze_pet_photos` | photos[], pet_name | Status | 分析宠物状态 |
| `compare_pet_status` | current, previous | Trend | 对比状态变化 |

### 4.4 订单与提醒 (order_history) - v2.0 新增

| 函数 | 输入 | 输出 | 描述 |
|------|------|------|------|
| `get_order_history` | user_id, order_type?, status?, limit? | [Order] | 查询历史订单 |
| `rate_service` | order_id, rating, comment? | RatingResult | 评价服务 |
| `check_pet_reminders` | user_id | [Reminder] | 检查宠物提醒 |

## 5. API 接口设计

### 聊天接口
```
POST /api/chat
Request: { "message": "我要出差3天", "history": [...], "session_id": "...", "user_id": "..." }
Response: { 
    "response": "好的，我帮您...", 
    "session_id": "...",
    "card_type": "order",        // v2.0 新增：卡片类型
    "card_data": { ... }         // v2.0 新增：卡片数据
}
```

### 流式聊天 (v2.0 增强)
```
POST /api/chat/stream
Request: { "message": "..." }
Response: SSE 流
  event: session
  data: {"session_id": "sess_xxx"}

  event: agent_status
  data: {"message": "🔍 正在搜索可用保姆...", "tool": "search_sitter"}

  event: tool_result
  data: {"tool": "search_sitter", "card_type": "sitter_list", "card_data": {...}}

  event: text
  data: {"content": "好的"}

  event: card
  data: {"card_type": "sitter_list", "card_data": {...}}

  event: done
  data: {"session_id": "sess_xxx"}
```

### 视觉识别
```
POST /api/vision/recognize
Request: multipart/form-data { file: <image> }
Response: {
  "pet_type": "cat",
  "species_guess": "英国短毛猫",
  "confidence": 0.92,
  "estimated_weight_kg": 4.5,
  "personality": ["温顺", "安静"]
}
```

### 会话管理 (v2.0 新增)
```
GET  /api/sessions/{session_id}     → 获取会话历史
POST /api/sessions                   → 创建新会话
PUT  /api/sessions/{session_id}      → 更新会话消息
```

### 提醒接口 (v2.0 新增)
```
GET /api/reminders?user_id=xxx
Response: {
    "reminders": [
        {"icon": "💉", "text": "柴米的狂犬疫苗已过期", "urgent": true, "type": "vaccine"},
        {"icon": "🛒", "text": "猫粮库存不足", "urgent": false, "type": "supply"}
    ],
    "total": 2,
    "urgent_count": 1
}
```

### 订单接口 (v2.0 新增)
```
GET  /api/orders?user_id=xxx&type=home_care  → 历史订单
POST /api/orders/{order_id}/rate?rating=5&comment=很好  → 评价订单
```

## 6. 技术选型

| 组件 | 技术 | 理由 |
|------|------|------|
| LLM | Qwen-3.6-Plus | 中文能力强，Function Calling 支持 |
| VLM | Qwen-VL-2.0-Pro | 多模态理解，识别准确 |
| 后端框架 | FastAPI | 高性能，异步支持，自动文档 |
| 数据库 | SQLite/PostgreSQL | 开发便捷，生产可靠 |
| 前端 | Vanilla JS + CSS Variables | 轻量级，主题切换，富卡片渲染 |

## 7. 商业价值

### 用户价值
- **时间节省**：一句话完成预约，无需多 App 切换
- **安心托付**：保姆评价透明，实时报告推送
- **出行无忧**：宠物友好地点一键查询，行程自动规划
- **主动关怀**：疫苗到期、库存不足自动提醒

### 平台价值
- **新品类补齐**：上门照护、宠物打车是新服务品类
- **GMV 增长**：每次对话可能触发多笔订单
- **用户粘性**：AI 管家 + 主动提醒形成用户习惯依赖

### 差异化优势
- **AI 驱动**：自然语言交互，比传统 App 更高效
- **多模态**：拍照识别、状态解读是竞品没有的功能
- **一站式**：覆盖养宠全场景，无需多 App
- **富卡片体验**：时间轴、订单卡片等提升交互品质

---

*文档版本：v2.0 | 更新日期：2026-05-16*
