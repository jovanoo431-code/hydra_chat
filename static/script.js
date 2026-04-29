// ==========================================
// 🔥 HYDRA CORE - FRONTEND ENGINE (script.js)
// Questo file contiene la logica commerciale e UI dell'applicazione.
// ==========================================

'use strict';

const API_BASE = '';
const AppState = {
    currentChatId: null,
    isProcessing: false,
    selectedFile: null,
    selectedFileB64: null,
    abortController: null,
    conversations: [],
    messages: [],
    theme: 'cream',
    currentPlan: null,
    isFarming: false,
    settings: {
        systemPrompt: '',
        nodeCount: 3,
        roles: ['Senior Developer', 'Technical Writer', 'Security Expert']
    }
};

// --- INITIALIZATION ---
window.addEventListener('DOMContentLoaded', () => {
    const savedSettings = localStorage.getItem('hydra_settings');
    if (savedSettings) {
        const parsed = JSON.parse(savedSettings);
        Object.assign(AppState.settings, parsed);
        if (parsed.theme) setTheme(parsed.theme);
        const sysPromptEl = document.getElementById('system-prompt-elite');
        if (sysPromptEl && AppState.settings.systemPrompt) {
            sysPromptEl.value = AppState.settings.systemPrompt;
        }
    }

    startHeartbeatMonitor();

    const chatCont = document.getElementById('chat-container');
    const fab = document.getElementById('scroll-fab');
    if (chatCont) {
        chatCont.addEventListener('scroll', () => {
            if (!fab) return;
            if (chatCont.scrollHeight - chatCont.scrollTop - chatCont.clientHeight > 100) {
                fab.classList.remove('opacity-0', 'pointer-events-none');
                fab.classList.add('opacity-100', 'pointer-events-auto');
            } else {
                fab.classList.add('opacity-0', 'pointer-events-none');
                fab.classList.remove('opacity-100', 'pointer-events-auto');
            }
        });
    }

    if (typeof marked !== 'undefined') {
        marked.setOptions({ breaks: true, gfm: true, headerIds: false });
    }

    loadSidebar();
    document.addEventListener('keydown', handleGlobalKeydown);
    const promptInput = document.getElementById('prompt-input');
    if (promptInput) {
        promptInput.addEventListener('keydown', handleInputKeydown);
    }
    document.addEventListener('click', () => {
        const ctxMenu = document.getElementById('ctx-menu');
        if (ctxMenu) ctxMenu.classList.add('hidden');
    });

    if (typeof lucide !== 'undefined') lucide.createIcons();
    console.log('[Hydra Core] Engine fully loaded.');
});

// --- UI & TOAST ---
function toast(msg, type = 'success') {
    const zone = document.getElementById('toast-zone');
    if (!zone) return;
    const t = document.createElement('div');
    t.className = 'toast';
    let icon = type === 'success' ? '<i data-lucide="check-circle-2" class="w-5 h-5 success"></i>' : '<i data-lucide="alert-circle" class="w-5 h-5 error"></i>';
    t.innerHTML = `${icon} <span>${msg}</span>`;
    zone.appendChild(t);
    if (typeof lucide !== 'undefined') lucide.createIcons({ root: t });
    setTimeout(() => { t.classList.add('closing'); setTimeout(() => t.remove(), 300); }, 3500);
}

function showLoader() {
    const container = document.getElementById('chat-container');
    if (!container) return;
    const wrap = document.createElement('div');
    wrap.id = 'loading-bubble';
    wrap.className = 'w-full max-w-4xl flex justify-start gap-4 mb-6 animate-fade';
    wrap.innerHTML = `<div class="w-8 h-8 flex-shrink-0 mt-1"><i data-lucide="loader-2" class="animate-spin"></i></div><div class="flex gap-1.5 px-4 h-10 items-center bg-white rounded-xl border border-gray-100"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div>`;
    container.appendChild(wrap);
    if (typeof lucide !== 'undefined') lucide.createIcons({ root: wrap });
    scrollToBottom();
}

function hideLoader() { const l = document.getElementById('loading-bubble'); if (l) l.remove(); }

function scrollToBottom() {
    const c = document.getElementById('chat-container');
    if (c) c.scrollTo({ top: c.scrollHeight, behavior: 'smooth' });
}

function toggleWelcomeScreen(show) {
    const ws = document.getElementById('welcome-screen');
    if (ws) { ws.style.display = show ? 'flex' : 'none'; ws.style.opacity = show ? '1' : '0'; }
}

// --- CHAT LOGIC ---
async function sendMessage() {
    const input = document.getElementById('prompt-input');
    const text = input.value.trim();
    if (!text && !AppState.selectedFile) return;
    if (AppState.isProcessing) return;

    input.value = '';
    onInputChange(input);
    AppState.isProcessing = true;
    updateUIProcessing(true);

    const { bubble } = appendBubble('assistant', '...', true);
    let currentMarkdown = "";

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.host || '127.0.0.1:8000';
    const ws = new WebSocket(`${wsProtocol}//${host}/v1/chat/stream`);

    AppState.abortController = { abort: () => ws.close() };

    ws.onopen = () => {
        const payload = {
            model: document.getElementById('model-selector').value,
            messages: [{ role: 'user', content: text }],
            conversation_id: AppState.currentChatId
        };
        if (AppState.selectedFile) {
            payload.messages[0].file_name = AppState.selectedFile;
            payload.messages[0].file_b64 = AppState.selectedFileB64;
            clearFile();
        }
        ws.send(JSON.stringify(payload));
    };

    ws.onmessage = (e) => {
        const data = JSON.parse(e.data);
        if (data.type === "chunk") {
            currentMarkdown += data.content;
            renderAssistantContent(bubble, currentMarkdown);
            scrollToBottom();
        } else if (data.type === "done") {
            renderAssistantContent(bubble, data.content);
            if (data.conversation_id) AppState.currentChatId = data.conversation_id;
            loadSidebar();
            finishRequest();
        } else if (data.type === "error") {
            bubble.innerHTML = `❌ Error: ${data.content}`;
            finishRequest();
        }
    };

    ws.onclose = () => finishRequest();
    ws.onerror = () => { bubble.innerHTML = "❌ Connection failed"; finishRequest(); };

    function finishRequest() {
        AppState.isProcessing = false;
        AppState.abortController = null;
        updateUIProcessing(false);
    }
}

function updateUIProcessing(busy) {
    const send = document.getElementById('send-button');
    const stop = document.getElementById('stop-button');
    const multi = document.getElementById('multi-button');
    if (send) send.classList.toggle('hidden', busy);
    if (multi) multi.classList.toggle('hidden', busy);
    if (stop) stop.classList.toggle('hidden', !busy);
}

function appendBubble(role, text, autoScroll = true) {
    toggleWelcomeScreen(false);
    const container = document.getElementById('chat-container');
    const wrap = document.createElement('div');
    wrap.className = `w-full max-w-4xl flex flex-col ${role === 'user' ? 'items-end' : 'items-start'} mb-6 animate-slide-up`;
    const bubble = document.createElement('div');
    if (role === 'user') {
        bubble.className = "user-bubble p-4 rounded-xl bg-gray-100 text-sm";
        bubble.innerText = text;
    } else {
        bubble.className = "w-full text-sm markdown-body";
        renderAssistantContent(bubble, text);
    }
    wrap.appendChild(bubble);
    container.appendChild(wrap);
    if (autoScroll) scrollToBottom();
    AppState.messages.push({ role, content: text });
    return { wrap, bubble };
}

function renderAssistantContent(bubble, text) {
    if (typeof marked !== 'undefined') bubble.innerHTML = marked.parse(text);
    else bubble.innerText = text;
    if (typeof Prism !== 'undefined') bubble.querySelectorAll('pre code').forEach(b => Prism.highlightElement(b));
}

// --- SIDEBAR & CHATS ---
async function loadSidebar() {
    const res = await fetch('/v1/conversations');
    const data = await res.json();
    const list = document.getElementById('conversation-list');
    if (!list) return;
    list.innerHTML = data.map(c => `
        <div onclick="selectChat('${c.id}')" class="p-2 hover:bg-gray-100 rounded cursor-pointer truncate text-xs ${AppState.currentChatId === c.id ? 'bg-gray-200 font-bold' : ''}">
            ${c.title}
        </div>
    `).join('');
}

async function selectChat(id) {
    if (AppState.isProcessing) return;
    AppState.currentChatId = id;
    const res = await fetch(`/v1/conversations/${id}`);
    const msgs = await res.json();
    const container = document.getElementById('chat-container');
    container.innerHTML = '';
    msgs.forEach(m => appendBubble(m.role, m.content, false));
    scrollToBottom();
    loadSidebar();
}

function startNewChat() {
    AppState.currentChatId = null;
    AppState.messages = [];
    document.getElementById('chat-container').innerHTML = '';
    toggleWelcomeScreen(true);
    loadSidebar();
}

// --- ELITE & PIPELINES ---
window.startWebPipeline = function () {
    const input = document.getElementById('prompt-input');
    const val = input.value.trim();
    if (!val) return toast('Input richiesto', 'error');
    if (typeof WebPipeline === 'undefined') return toast('WebPipeline missing', 'error');
    input.value = '';
    WebPipeline.start(val);
};

window.startCodeForge = function () {
    const input = document.getElementById('prompt-input');
    const val = input.value.trim();
    if (val.length < 10) return toast('Input troppo corto', 'error');
    if (typeof CodePipeline === 'undefined') return toast('CodeForge missing', 'error');
    input.value = '';
    CodePipeline.start(val, 'python');
};

// --- UTILS ---
function toggleSidebar() { document.getElementById('sidebar').classList.toggle('-translate-x-full'); }
function onInputChange(el) { el.style.height = 'auto'; el.style.height = el.scrollHeight + 'px'; }
function setTheme(n) { document.body.className = n === 'cream' ? '' : `theme-${n}`; }
function clearFile() { AppState.selectedFile = null; document.getElementById('file-preview').classList.add('hidden'); }
async function startHeartbeatMonitor() { /* ... heartbeat logic ... */ }
function escapeHtml(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
function handleInputKeydown(e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } }
function handleGlobalKeydown(e) { if (e.key === 'Escape') { /* close modals */ } }

// --- CANVAS & ARTIFACTS ---
function openCanvas(h) {
    const frame = document.getElementById('canvas-frame');
    frame.srcdoc = decodeURIComponent(h);
    document.getElementById('canvas-modal').classList.remove('hidden');
}
function closeCanvas() { document.getElementById('canvas-modal').classList.add('hidden'); }