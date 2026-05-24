// ===== PetMate Frontend Application - v2.1 多用户版 =====

const chatArea = document.getElementById('chatArea');
const input = document.getElementById('input');
const sendBtn = document.getElementById('sendBtn');
const statusEl = document.getElementById('status');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('overlay');
const reminderSection = document.getElementById('reminderSection');

let conversationHistory = [];
let sessionId = localStorage.getItem('petmate_session_id') || null;
let completedActions = [];

// ===== 多用户支持 =====
const DEFAULT_USER_ID = '00000000-0000-0000-0000-000000000001';
let currentUserId = localStorage.getItem('petmate_user_id') || DEFAULT_USER_ID;
let currentUserName = localStorage.getItem('petmate_user_name') || '小明';

function getUserId() { return currentUserId; }

// ===== Theme =====
function initTheme() {
    if (localStorage.getItem('petmate_theme') === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
}
function toggleTheme() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    document.documentElement.setAttribute('data-theme', isDark ? 'light' : 'dark');
    localStorage.setItem('petmate_theme', isDark ? 'light' : 'dark');
}

// ===== Session Persistence =====
function saveSession() {
    localStorage.setItem('petmate_session', JSON.stringify({
        id: sessionId,
        history: conversationHistory.slice(-50),
        actions: completedActions,
        updated_at: new Date().toISOString()
    }));
}
function loadSession() {
    try {
        const saved = localStorage.getItem('petmate_session');
        if (saved) {
            const data = JSON.parse(saved);
            if (data.history && data.history.length > 0) {
                conversationHistory = data.history;
                completedActions = data.actions || [];
                chatArea.innerHTML = '';
                for (const msg of conversationHistory) {
                    addMessageToDOM(msg.role === 'user' ? 'user' : 'assistant', msg.content, msg.cardType, msg.cardData);
                }
                return true;
            }
        }
    } catch(e) { console.error('Session load failed:', e); }
    return false;
}

// ===== Reminders =====
function loadReminders() {
    fetch(`/api/reminders?user_id=${getUserId()}`)
        .then(r => r.json())
        .then(data => { if (data.reminders && data.reminders.length > 0) renderReminders(data.reminders); })
        .catch(() => renderReminders([
            { icon: '💉', text: '柴米的狂犬疫苗已过期，建议尽快补种', urgent: true },
            { icon: '🛒', text: '猫粮库存可能不足，建议补货', urgent: false },
            { icon: '☀️', text: '夏季防暑提醒：注意宠物避暑降温', urgent: false }
        ]));
}
function renderReminders(reminders) {
    let html = '<h3>🔔 提醒</h3>';
    reminders.slice(0, 5).forEach(r => {
        html += `<div class="reminder-item ${r.urgent ? 'urgent' : ''}" onclick="sendQuick('${r.text}')">
            <span class="reminder-icon">${r.icon}</span>
            <span class="reminder-text">${r.text}</span></div>`;
    });
    reminderSection.innerHTML = html;
}

// ===== Sidebar =====
function toggleSidebar() { sidebar.classList.toggle('open'); overlay.classList.toggle('active'); }

// ===== 动态加载侧边栏宠物列表 =====
function loadSidebarPets() {
    const petList = document.getElementById('petList');
    fetch(`/api/pets?user_id=${getUserId()}`)
        .then(r => r.json())
        .then(data => {
            const pets = data.pets || [];
            if (pets.length === 0) {
                petList.innerHTML = '<div style="padding:16px;color:#999;text-align:center;font-size:13px;">暂无宠物数据</div>';
                return;
            }
            petList.innerHTML = pets.map(pet => {
                const emoji = pet.species === 'cat' ? '🐱' : pet.species === 'dog' ? '🐶' : pet.species === 'rabbit' ? '🐰' : '🐹';
                const weight = pet.weight_kg ? pet.weight_kg + 'kg' : '';
                const breed = pet.breed || '';
                const tags = (pet.temperament || []).slice(0, 2).map(t => `<span class="tag">${t}</span>`).join('');
                return `<div class="pet-card" onclick="sendQuick('查看${pet.name}的档案')">
                    <div class="avatar">${emoji}</div>
                    <div class="name">${pet.name}</div>
                    <div class="info">${breed} · ${weight}</div>
                    <div class="tags">${tags}</div>
                </div>`;
            }).join('');
        })
        .catch(() => {
            // 降级：显示默认宠物
            petList.innerHTML = `
                <div class="pet-card" onclick="sendQuick('查看柴米的档案')">
                    <div class="avatar">🐱</div><div class="name">柴米</div>
                    <div class="info">英国短毛猫 · 4.5kg</div>
                    <div class="tags"><span class="tag">温顺</span><span class="tag">爱撒娇</span></div>
                </div>
                <div class="pet-card" onclick="sendQuick('查看旺财的档案')">
                    <div class="avatar">🐶</div><div class="name">旺财</div>
                    <div class="info">柯基 · 12.5kg</div>
                    <div class="tags"><span class="tag">活泼</span><span class="tag">贪吃</span></div>
                </div>
                <div class="pet-card" onclick="sendQuick('查看团子的档案')">
                    <div class="avatar">🐱</div><div class="name">团子</div>
                    <div class="info">橘猫 · 6.8kg</div>
                    <div class="tags"><span class="tag">贪吃</span><span class="tag">慵懒</span></div>
                </div>`;
        });
}

// ===== 用户切换弹窗 =====
function showUserSwitcher() {
    const DEMO_USERS = [
        { id: '00000000-0000-0000-0000-000000000001', name: '小明', addr: '望京' },
        { id: '00000000-0000-0000-0000-000000000002', name: '张三', addr: '中关村' },
        { id: '00000000-0000-0000-0000-000000000003', name: '李四', addr: '三里屯' },
        { id: '00000000-0000-0000-0000-000000000004', name: '王五', addr: '王府井' },
        { id: '00000000-0000-0000-0000-000000000005', name: '赵六', addr: '西单' },
        { id: '00000000-0000-0000-0000-000000000006', name: '小芳', addr: '国贸' },
        { id: '00000000-0000-0000-0000-000000000007', name: '大伟', addr: '丽泽' },
        { id: '00000000-0000-0000-0000-000000000008', name: '晓红', addr: '通州' },
    ];
    
    let modal = document.getElementById('userSwitchModal');
    if (!modal) {
        modal = document.createElement('div');
        modal.id = 'userSwitchModal';
        modal.style.cssText = 'position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.5);z-index:1000;display:flex;align-items:center;justify-content:center;';
        document.body.appendChild(modal);
    }
    
    const currentUser = getUserId();
    modal.innerHTML = `<div style="background:white;border-radius:20px;padding:24px;max-width:400px;width:90%;max-height:80vh;overflow-y:auto;">
        <h3 style="margin:0 0 16px;font-size:18px;text-align:center;">👤 切换用户</h3>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            ${DEMO_USERS.map(u => `
                <div onclick="switchUser('${u.id}','${u.name}')" style="padding:12px;border:2px solid ${u.id === currentUser ? '#ff9500' : '#eee'};border-radius:10px;cursor:pointer;text-align:center;transition:all 0.2s;${u.id === currentUser ? 'background:#fff3e0;' : ''}">
                    <div style="font-weight:600;font-size:14px;">${u.name}</div>
                    <div style="font-size:12px;color:#999;">📍 ${u.addr}</div>
                    ${u.id === currentUser ? '<div style="font-size:11px;color:#ff9500;margin-top:4px;">✓ 当前</div>' : ''}
                </div>
            `).join('')}
        </div>
        <button onclick="closeUserSwitcher()" style="width:100%;margin-top:16px;padding:10px;border:none;border-radius:10px;background:#f0f0f0;font-size:14px;cursor:pointer;">关闭</button>
    </div>`;
    modal.style.display = 'flex';
}

function closeUserSwitcher() {
    const modal = document.getElementById('userSwitchModal');
    if (modal) modal.style.display = 'none';
}

function switchUser(uid, uname) {
    currentUserId = uid;
    currentUserName = uname;
    localStorage.setItem('petmate_user_id', uid);
    localStorage.setItem('petmate_user_name', uname);
    // 清除旧会话
    conversationHistory = [];
    completedActions = [];
    sessionId = null;
    localStorage.removeItem('petmate_session');
    localStorage.removeItem('petmate_session_id');
    chatArea.innerHTML = '';
    // 重新加载
    loadSidebarPets();
    loadReminders();
    closeUserSwitcher();
    addMessageToDOM('assistant', `已切换到用户「${uname}」，有什么可以帮您的吗？`);
}

// ===== Quick Send =====
function sendQuick(text) {
    input.value = text; sendMessage();
    if (window.innerWidth <= 768) toggleSidebar();
}

// ===== Keyboard =====
function handleKey(e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } }

// ===== Image Upload =====
function uploadImage() { document.getElementById('imageInput').click(); }
function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    // 前端文件大小校验（5MB）
    if (file.size > 5 * 1024 * 1024) {
        addMessageToDOM('user', '📷 [上传了照片: ' + file.name + ']');
        addMessageToDOM('assistant', '抱歉，图片文件过大，请上传小于 5MB 的图片，建议压缩后重试 📏');
        event.target.value = '';
        return;
    }
    const reader = new FileReader();
    reader.onload = function(e) {
        addMessageToDOM('user', '📷 [上传了照片: ' + file.name + ']');
        addThinking(); statusEl.textContent = '正在识别...';
        const formData = new FormData(); formData.append('file', file);
        fetch('/api/vision/recognize', { method: 'POST', body: formData })
            .then(r => r.json()).then(data => {
                removeThinking();
                if (data.error) {
                    // 根据错误类型显示友好提示
                    let errorMsg = data.error;
                    if (data.error_code === 'IPInfringementSuspect') {
                        errorMsg = '您上传的图片可能涉及版权保护内容，未能通过内容审核。建议拍摄您自己的宠物照片再试 📸';
                    } else if (data.error_code === 'ContentFilter') {
                        errorMsg = '图片未能通过内容安全审核，请确认图片内容后重试 🔍';
                    } else if (data.error_code === 'EmptyResponse') {
                        errorMsg = 'AI 模型未能识别图片内容，可能是模型配置有误或图片格式不支持。请检查后端 QWEN_VL_MODEL 配置 🔧';
                    } else if (data.error_code === 'InvalidImage' || data.error_code === 'FileTooLarge') {
                        errorMsg = data.error + '，请上传 JPG/PNG 格式且小于 5MB 的图片 🖼️';
                    }
                    // 如果有 fallback 数据，仍然显示识别卡片，但加上提示
                    if (data.fallback && data.pet_type) {
                        addMessageToDOM('assistant', '⚠️ ' + errorMsg + '\n\n已为您生成参考信息（仅供参考，请手动确认）：', 'recognition', data);
                        conversationHistory.push({ role: 'user', content: '📷 上传照片识别' });
                        conversationHistory.push({ role: 'assistant', content: '识别受限，提供参考信息', cardType: 'recognition', cardData: data });
                        saveSession();
                    } else {
                        addMessageToDOM('assistant', '抱歉，图片识别失败：' + errorMsg);
                    }
                }
                else {
                    addMessageToDOM('assistant', '我识别到了您的宠物信息！', 'recognition', data);
                    conversationHistory.push({ role: 'user', content: '📷 上传照片识别' });
                    conversationHistory.push({ role: 'assistant', content: '识别到宠物信息', cardType: 'recognition', cardData: data });
                    saveSession();
                }
                statusEl.textContent = '已连接';
            }).catch(() => { removeThinking(); addMessageToDOM('assistant', '图片上传失败，请检查网络后重试 🔄'); statusEl.textContent = '连接失败'; });
    };
    reader.readAsDataURL(file); event.target.value = '';
}

// ===== DOM Rendering =====
function escapeHtml(t) { const d = document.createElement('div'); d.textContent = t; return d.innerHTML; }

// ===== Markdown Rendering =====
function renderMarkdown(text) {
    // marked.js v15: 浏览器全局变量结构
    // window.marked = { parse: fn, marked: fn, setOptions: fn, ... }
    try {
        var m = (typeof marked !== 'undefined') ? marked : null;
        if (!m) return escapeHtml(text).replace(/\n/g, '<br>');
        
        // 优先使用 marked.parse，其次 marked.marked（v15 兼容）
        var parseFn = (typeof m.parse === 'function') ? m.parse
                    : (typeof m.marked === 'function') ? m.marked
                    : (typeof m === 'function') ? m : null;
        
        if (parseFn) {
            return parseFn(text, { breaks: true, gfm: true });
        }
    } catch(e) {
        console.warn('Markdown render failed:', e);
    }
    // 降级：纯文本 + 换行
    return escapeHtml(text).replace(/\n/g, '<br>');
}

function addMessageToDOM(role, content, cardType, cardData) {
    const div = document.createElement('div');
    div.className = 'message ' + role;
    const av = document.createElement('div');
    av.className = 'msg-avatar';
    av.textContent = role === 'user' ? '👤' : '🐱';
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    if (cardType && cardData) {
        // 有富卡片时：Markdown渲染文本 + 富卡片
        bubble.classList.add('md-content');
        bubble.innerHTML = renderMarkdown(content) + renderRichCard(cardType, cardData);
    } else if (role === 'assistant') {
        // 助手消息：Markdown渲染
        bubble.classList.add('md-content');
        bubble.innerHTML = renderMarkdown(content);
    } else {
        // 用户消息：纯文本
        bubble.textContent = content;
    }
    div.appendChild(av); div.appendChild(bubble);
    chatArea.appendChild(div); chatArea.scrollTop = chatArea.scrollHeight;
    return bubble;
}

// ===== Agent Status =====
function addAgentStatus(text) {
    const existing = document.querySelectorAll('.agent-status');
    existing.forEach(e => e.remove());
    const div = document.createElement('div');
    div.className = 'agent-status';
    div.innerHTML = '<div class="spinner"></div><span>' + escapeHtml(text) + '</span>';
    const lastMsg = chatArea.lastElementChild;
    if (lastMsg) { lastMsg.appendChild(div); chatArea.scrollTop = chatArea.scrollHeight; }
}
function removeAgentStatus() { document.querySelectorAll('.agent-status').forEach(e => e.remove()); }

// ===== Thinking Animation =====
function addThinking() {
    const div = document.createElement('div');
    div.className = 'message assistant'; div.id = 'thinking';
    div.innerHTML = '<div class="msg-avatar">🐱</div><div class="bubble"><div class="thinking"><span></span><span></span><span></span></div></div>';
    chatArea.appendChild(div); chatArea.scrollTop = chatArea.scrollHeight;
}
function removeThinking() { const t = document.getElementById('thinking'); if (t) t.remove(); }

// ===== Action Summary =====
function addActionSummary(action) {
    completedActions.push(action);
    const lastBubble = chatArea.lastElementChild?.querySelector('.bubble');
    if (lastBubble) {
        const summary = document.createElement('div');
        summary.className = 'action-summary';
        summary.innerHTML = '<div class="summary-title">✅ 本次对话已完成</div>' +
            completedActions.map(a => '<div class="summary-item">✓ ' + escapeHtml(a) + '</div>').join('');
        lastBubble.appendChild(summary);
    }
}

// ===== Rich Card Renderer =====
function renderRichCard(type, data) {
    switch(type) {
        case 'plan': return renderPlanCard(data);
        case 'itinerary': return renderItineraryCard(data);
        case 'order': return renderOrderCard(data);
        case 'pet_status': return renderPetStatusCard(data);
        case 'sitter_list': return renderSitterListCard(data);
        case 'recognition': return renderRecognitionCard(data);
        case 'triage': return renderTriageCard(data);
        case 'order_history': return renderOrderHistoryCard(data);
        default: return '';
    }
}

function renderPlanCard(d) {
    const steps = d.steps || d.timeline || [];
    if (!steps.length) return '';
    let h = '<div class="rich-card plan-card"><div class="card-header"><span class="card-icon">📋</span> 服务计划</div><div class="card-body"><ol class="plan-steps">';
    steps.forEach((s, i) => {
        const title = s.activity || s.title || s.name || '步骤'+(i+1);
        const detail = s.description || s.pet_note || '';
        const time = s.time || (s.duration_minutes ? s.duration_minutes+'分钟' : '');
        const cost = s.cost ? '¥'+s.cost : '';
        h += '<li><span class="step-num">'+(i+1)+'</span><div class="step-content"><div class="step-title">'+escapeHtml(title)+'</div>';
        if (detail) h += '<div class="step-detail">'+escapeHtml(detail)+'</div>';
        h += '<div class="step-meta">'+(time?'<span>⏱ '+time+'</span>':'')+(cost?'<span>💰 '+cost+'</span>':'')+'</div></div></li>';
    });
    h += '</ol></div><div class="card-footer"><button class="card-btn card-btn-secondary" onclick="sendQuick(\'修改计划\')">修改</button><button class="card-btn card-btn-primary" onclick="sendQuick(\'确认这个计划\')">确认计划</button></div></div>';
    return h;
}

function renderItineraryCard(d) {
    const tl = d.timeline || [];
    if (!tl.length) return '';
    let h = '<div class="rich-card itinerary-card"><div class="card-header"><span class="card-icon">📅</span> 行程规划</div><div class="card-body"><div class="itinerary-timeline">';
    tl.forEach(item => {
        h += '<div class="timeline-item"><div class="time-label">'+escapeHtml(item.time||'')+'</div>';
        h += '<div class="activity-name">'+escapeHtml(item.activity||'')+'</div>';
        if (item.poi_name) h += '<div class="poi-name">📍 '+escapeHtml(item.poi_name)+'</div>';
        if (item.pet_note) h += '<div class="pet-note">🐾 '+escapeHtml(item.pet_note)+'</div>';
        if (item.cost) h += '<div class="cost">💰 ¥'+item.cost+'</div>';
        h += '</div>';
    });
    h += '</div>';
    if (d.total_cost || d.total_duration_minutes) {
        h += '<div class="itinerary-summary"><div class="summary-stat"><div class="stat-value">'+(d.total_duration_minutes||'--')+'分钟</div><div class="stat-label">总时长</div></div>';
        h += '<div class="summary-stat"><div class="stat-value">¥'+(d.total_cost||'--')+'</div><div class="stat-label">预估费用</div></div>';
        h += '<div class="summary-stat"><div class="stat-value">'+tl.length+'</div><div class="stat-label">活动数</div></div></div>';
    }
    h += '</div><div class="card-footer"><button class="card-btn card-btn-secondary" onclick="sendQuick(\'帮我叫个宠物打车\')">🚕 打车</button><button class="card-btn card-btn-primary" onclick="sendQuick(\'确认行程\')">确认行程</button></div></div>';
    return h;
}

function renderOrderCard(d) {
    const sitter = d.sitter_name || d.booking?.sitter_name || '保姆';
    const price = d.total_price || d.booking?.total_price || d.payment?.amount || 0;
    const startDate = d.date_range?.start || d.booking?.date_range?.start || '';
    const endDate = d.date_range?.end || d.booking?.date_range?.end || '';
    let h = '<div class="rich-card order-card"><div class="card-header"><span class="card-icon">✅</span> 预约确认</div><div class="card-body">';
    h += '<div class="sitter-info"><div class="sitter-avatar">👩</div><div><div class="sitter-name">'+escapeHtml(sitter)+'</div><div class="sitter-rating">⭐ 专业保姆</div></div></div>';
    h += '<div class="order-details"><div class="detail-row"><span class="label">📅 服务日期</span><span class="value">'+escapeHtml(startDate)+(endDate?' 至 '+escapeHtml(endDate):'')+'</span></div>';
    const pets = d.pets || d.booking?.pets || [];
    if (pets.length) {
        const petNames = pets.map(p => typeof p === 'string' ? p : p.name).join('、');
        h += '<div class="detail-row"><span class="label">🐾 服务对象</span><span class="value">'+escapeHtml(petNames)+'</span></div>';
    }
    h += '<div class="detail-row"><span class="label">📋 状态</span><span class="value" style="color:var(--green)">已创建</span></div></div>';
    h += '<div class="price-row"><span>总计</span><span class="total-price">¥'+price+'</span></div></div>';
    h += '<div class="card-footer"><button class="card-btn card-btn-secondary" onclick="sendQuick(\'修改预约\')">修改</button><button class="card-btn card-btn-primary" onclick="sendQuick(\'确认支付\')">确认支付</button></div></div>';
    return h;
}

function renderPetStatusCard(d) {
    const ps = d.pet_status || {};
    const notes = d.notes || '';
    let h = '<div class="rich-card pet-status-card"><div class="card-header"><span class="card-icon">📊</span> 宠物状态报告</div><div class="card-body"><div class="status-tags">';
    for (const [name, s] of Object.entries(ps)) {
        if (typeof s === 'object') {
            if (s.mood) h += '<span class="status-tag '+(s.mood==='良好'||s.mood==='开心'?'good':'warning')+'">😊 '+name+': '+escapeHtml(s.mood)+'</span>';
            if (s.appetite) h += '<span class="status-tag good">🍽 '+name+': '+escapeHtml(s.appetite)+'</span>';
            if (s.activity) h += '<span class="status-tag good">🏃 '+name+': '+escapeHtml(s.activity)+'</span>';
        }
    }
    h += '</div>';
    if (notes) h += '<div class="sitter-note">📝 '+escapeHtml(notes)+'</div>';
    if (d.ai_summary) h += '<div style="margin-top:8px;font-size:13px;color:var(--text-secondary);">🤖 AI 解读：'+escapeHtml(d.ai_summary)+'</div>';
    h += '</div></div>';
    return h;
}

function renderSitterListCard(d) {
    const sitters = d.sitters || [];
    if (!sitters.length) return '';
    let h = '<div class="rich-card"><div class="card-header"><span class="card-icon">👩‍💼</span> 推荐保姆</div><div class="card-body">';
    sitters.slice(0,3).forEach((s,i) => {
        h += '<div style="display:flex;align-items:center;gap:12px;padding:10px 0;'+(i<2?'border-bottom:1px solid var(--border-light);':'')+'"><div style="width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,var(--primary-light),var(--primary));display:flex;align-items:center;justify-content:center;font-size:18px;">👩</div><div style="flex:1;"><div style="font-weight:600;font-size:14px;">'+escapeHtml(s.name)+'</div><div style="font-size:12px;color:var(--text-secondary);">⭐'+s.rating+' · '+(s.experience_years||0)+'年经验 · ¥'+s.price_per_visit+'/次</div></div><button class="card-btn card-btn-primary" onclick="sendQuick(\'选择'+s.name+'\')">选择</button></div>';
    });
    h += '</div><div class="card-footer"><span style="font-size:12px;color:var(--text-hint);">共找到 '+(d.total||sitters.length)+' 位保姆</span></div></div>';
    return h;
}

function renderRecognitionCard(d) {
    let h = '<div class="rich-card"><div class="card-header"><span class="card-icon">📸</span> AI 宠物识别</div><div class="card-body">';
    h += '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px;">';
    h += '<div><strong>类型：</strong>'+escapeHtml(d.pet_type||'未知')+'</div>';
    h += '<div><strong>品种：</strong>'+escapeHtml(d.species_guess||'未知')+'</div>';
    h += '<div><strong>体型：</strong>'+escapeHtml(d.size||'未知')+'</div>';
    h += '<div><strong>体重估算：</strong>'+(d.estimated_weight_kg||'--')+'kg</div>';
    h += '<div><strong>毛色：</strong>'+escapeHtml(d.color||'未知')+'</div>';
    h += '<div><strong>置信度：</strong>'+((d.confidence||0)*100).toFixed(0)+'%</div>';
    h += '</div>';
    if (d.personality) h += '<div style="margin-top:8px;"><strong>性格特征：</strong>'+d.personality.map(p=>'<span class="status-tag good" style="margin:2px;">'+escapeHtml(p)+'</span>').join('')+'</div>';
    if (d.health_notes) h += '<div style="margin-top:8px;font-size:12px;color:var(--text-secondary);">🏥 '+escapeHtml(d.health_notes)+'</div>';
    h += '</div><div class="card-footer"><button class="card-btn card-btn-primary" onclick="sendQuick(\'用这个识别结果创建宠物档案\')">创建档案</button></div></div>';
    return h;
}

function renderTriageCard(d) {
    const u = d.urgency || 'low';
    const cls = u === 'high' ? 'alert' : u === 'medium' ? 'warning' : 'good';
    let h = '<div class="rich-card"><div class="card-header"><span class="card-icon">🏥</span> AI 分诊结果</div><div class="card-body">';
    h += '<div style="margin-bottom:8px;"><span class="status-tag '+cls+'">紧急程度：'+escapeHtml(d.urgency_label||'一般')+'</span></div>';
    h += '<div style="font-size:13px;margin:8px 0;"><strong>建议：</strong>'+escapeHtml(d.advice||'')+'</div>';
    if (d.possible_conditions) h += '<div style="font-size:12px;color:var(--text-secondary);">可能原因：'+d.possible_conditions.map(c=>escapeHtml(c)).join('、')+'</div>';
    h += '</div><div class="card-footer"><button class="card-btn card-btn-secondary" onclick="sendQuick(\'查找附近宠物医院\')">🏥 找医院</button>';
    if (u !== 'low') h += '<button class="card-btn card-btn-primary" onclick="sendQuick(\'帮我预约宠物问诊\')">预约问诊</button>';
    h += '</div></div>';
    return h;
}

function renderOrderHistoryCard(d) {
    const orders = d.orders || [];
    if (!orders.length) return '';
    let h = '<div class="rich-card"><div class="card-header"><span class="card-icon">📦</span> 历史订单</div><div class="card-body">';
    orders.slice(0,5).forEach((o,i) => {
        const statusColor = o.status === 'completed' ? 'good' : o.status === 'in_progress' ? 'warning' : 'good';
        const statusText = o.status === 'completed' ? '已完成' : o.status === 'in_progress' ? '进行中' : '待处理';
        h += '<div style="padding:10px 0;'+(i<orders.slice(0,5).length-1?'border-bottom:1px solid var(--border-light);':'')+'"><div style="display:flex;justify-content:space-between;"><span style="font-weight:600;font-size:13px;">'+escapeHtml(o.order_type_name||o.order_type||'服务')+'</span><span class="status-tag '+statusColor+'">'+statusText+'</span></div>';
        h += '<div style="font-size:12px;color:var(--text-secondary);margin-top:4px;">📅 '+escapeHtml(o.date||o.created_at||'')+'</div>';
        if (o.total_price) h += '<div style="font-size:12px;color:var(--primary);">💰 ¥'+o.total_price+'</div>';
        h += '</div>';
    });
    h += '</div></div>';
    return h;
}

// ===== Detect card type from tool response data =====
function detectCardType(text, data) {
    if (!data) return null;
    if (data.sitters && Array.isArray(data.sitters)) return 'sitter_list';
    if (data.timeline && Array.isArray(data.timeline)) return 'itinerary';
    if (data.booking_id || data.booking) return 'order';
    if (data.pet_status) return 'pet_status';
    if (data.urgency) return 'triage';
    if (data.pet_type || data.species_guess) return 'recognition';
    if (data.orders && Array.isArray(data.orders)) return 'order_history';
    if (data.steps && Array.isArray(data.steps)) return 'plan';
    return null;
}

// ===== Send Message (Main Chat) =====
async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;
    
    sendBtn.disabled = true; input.value = '';
    addMessageToDOM('user', text);
    conversationHistory.push({ role: 'user', content: text });
    addThinking();
    statusEl.textContent = '思考中...';
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: text,
                history: conversationHistory.slice(-10),
                session_id: sessionId,
                user_id: getUserId()
            })
        });
        
        const data = await response.json();
        removeThinking();
        
        if (data.session_id) {
            sessionId = data.session_id;
            localStorage.setItem('petmate_session_id', sessionId);
        }
        
        if (data.response) {
            let cardType = null, cardData = null;
            if (data.card_type && data.card_data) {
                cardType = data.card_type;
                cardData = data.card_data;
            }
            
            addMessageToDOM('assistant', data.response, cardType, cardData);
            conversationHistory.push({ role: 'assistant', content: data.response, cardType, cardData });
            
            if (text.includes('预约') || text.includes('下单') || text.includes('确认')) {
                addActionSummary(data.response.substring(0, 30) + '...');
            }
        } else if (data.error) {
            addMessageToDOM('assistant', '抱歉，出错了：' + data.error);
        }
        
        statusEl.textContent = '已连接';
        saveSession();
        
    } catch (error) {
        removeThinking();
        addMessageToDOM('assistant', '抱歉，连接服务器失败，请检查后端是否启动。');
        statusEl.textContent = '连接失败';
    }
    
    sendBtn.disabled = false; input.focus();
}

// ===== Auto-resize textarea =====
input.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 100) + 'px';
});

// ===== Initialize =====
initTheme();
if (!loadSession()) {
    // Show welcome message if no saved session
}
loadSidebarPets();
loadReminders();
input.focus();

window.addEventListener('resize', function() {
    if (window.innerWidth > 768) { sidebar.classList.remove('open'); overlay.classList.remove('active'); }
});
