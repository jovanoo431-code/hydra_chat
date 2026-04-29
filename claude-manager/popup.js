// popup.js
let accounts = [];
let editingAccountId      = null;
let pendingCookies        = null;
let pendingLocalStorage   = null;
let pendingSessionStorage = null;
let pendingIndexedDB      = null;

document.addEventListener('DOMContentLoaded', async () => {
    await loadAccounts();
    await checkActiveTab();
    setupEventListeners();
});

function setupEventListeners() {
    document.getElementById('saveCurrentBtn').addEventListener('click', onSaveCurrent);
    document.getElementById('addAccountBtn').addEventListener('click', onAddAccount);

    document.getElementById('confirmSave').addEventListener('click', confirmSave);
    document.getElementById('cancelSave').addEventListener('click', closeSaveModal);
    document.getElementById('saveName').addEventListener('keydown', e => { if (e.key === 'Enter') confirmSave(); });

    document.getElementById('saveEdit').addEventListener('click', saveAccountEdit);
    document.getElementById('cancelEdit').addEventListener('click', closeEditModal);
    document.getElementById('editName').addEventListener('keydown', e => { if (e.key === 'Enter') saveAccountEdit(); });

    document.getElementById('confirmAdd').addEventListener('click', confirmAddAccount);
    document.getElementById('cancelAdd').addEventListener('click', closeAddModal);
}

async function checkActiveTab() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const onClaude = tab?.url?.includes('claude.ai');
    document.getElementById('statusBanner').classList.toggle('hidden', !!onClaude);
}

async function loadAccounts() {
    const result = await chrome.storage.local.get(['claudeAccounts']);
    accounts = result.claudeAccounts || [];
    renderAccounts();
}

function renderAccounts() {
    const accountsList = document.getElementById('accountsList');
    const emptyState   = document.getElementById('emptyState');

    if (accounts.length === 0) {
        emptyState.classList.remove('hidden');
        accountsList.innerHTML = '';
        return;
    }
    emptyState.classList.add('hidden');

    accountsList.innerHTML = accounts.map(account => `
        <div class="account-card" data-id="${account.id}">
            <div class="account-header">
                <div class="account-name">${account.name}</div>
                <div class="account-actions">
                    <button class="btn-icon edit" data-id="${account.id}" title="Rename">
                        <svg width="13" height="13" viewBox="0 0 14 14" fill="none">
                            <path d="M10 1L13 4L5 12H2V9L10 1Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                    <button class="btn-icon delete" data-id="${account.id}" title="Delete">
                        <svg width="13" height="13" viewBox="0 0 14 14" fill="none">
                            <path d="M2 4H12M5 4V2H9V4M4 4V12H10V4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                </div>
            </div>
            <div class="account-info">
                <div class="status-dot"></div>
                <span>Claude Account</span>
            </div>
            <div class="account-date">Saved ${new Date(account.timestamp).toLocaleDateString()}</div>
        </div>
    `).join('');

    accountsList.querySelectorAll('.account-card').forEach(card => {
        card.addEventListener('click', e => {
            if (!e.target.closest('.account-actions')) openAccount(card.dataset.id);
        });
    });
    accountsList.querySelectorAll('.edit').forEach(btn => {
        btn.addEventListener('click', e => { e.stopPropagation(); openEditModal(btn.dataset.id); });
    });
    accountsList.querySelectorAll('.delete').forEach(btn => {
        btn.addEventListener('click', e => { e.stopPropagation(); deleteAccount(btn.dataset.id); });
    });
}

// ── Capture full browser storage from active claude.ai tab ───────────────────

async function onSaveCurrent() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    if (!tab?.url?.includes('claude.ai')) {
        showNotification('Go to claude.ai first!');
        document.getElementById('statusBanner').classList.remove('hidden');
        return;
    }

    showNotification('Capturing session…');

    const cookieResponse = await chrome.runtime.sendMessage({ action: 'captureAllCookies' });
    if (!cookieResponse?.cookies?.length) {
        showNotification('No cookies found — are you logged in?');
        return;
    }

    let storageData = { local: {}, session: {}, idb: {} };
    try {
        const results = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            func: async () => {
                const local = {};
                for (let i = 0; i < localStorage.length; i++) {
                    const k = localStorage.key(i);
                    local[k] = localStorage.getItem(k);
                }

                const session = {};
                for (let i = 0; i < sessionStorage.length; i++) {
                    const k = sessionStorage.key(i);
                    session[k] = sessionStorage.getItem(k);
                }

                const idb = {};
                try {
                    const dbList = await indexedDB.databases();
                    for (const dbInfo of dbList) {
                        try {
                            const db = await new Promise((res, rej) => {
                                const r = indexedDB.open(dbInfo.name, dbInfo.version);
                                r.onsuccess = () => res(r.result);
                                r.onerror   = () => rej(r.error);
                            });

                            const dbDump = { version: dbInfo.version, stores: {}, storeMeta: {} };

                            for (const storeName of db.objectStoreNames) {
                                const tx    = db.transaction(storeName, 'readonly');
                                const store = tx.objectStore(storeName);

                                dbDump.storeMeta[storeName] = {
                                    keyPath:       store.keyPath,
                                    autoIncrement: store.autoIncrement,
                                };

                                const [keys, values] = await Promise.all([
                                    new Promise((res, rej) => {
                                        const r = store.getAllKeys();
                                        r.onsuccess = () => res(r.result);
                                        r.onerror   = () => rej(r.error);
                                    }),
                                    new Promise((res, rej) => {
                                        const r = store.getAll();
                                        r.onsuccess = () => res(r.result);
                                        r.onerror   = () => rej(r.error);
                                    }),
                                ]);

                                dbDump.stores[storeName] = keys.map((k, i) => ({ key: k, value: values[i] }));
                            }

                            db.close();
                            idb[dbInfo.name] = dbDump;
                        } catch (_) {}
                    }
                } catch (_) {}

                return { local, session, idb };
            },
        });
        storageData = results[0]?.result || storageData;
    } catch (e) {
        console.warn('Storage capture partial failure (non-critical):', e);
    }

    pendingCookies        = cookieResponse.cookies;
    pendingLocalStorage   = storageData.local;
    pendingSessionStorage = storageData.session;
    pendingIndexedDB      = storageData.idb;

    const defaultName = `Claude ${accounts.length + 1}`;
    document.getElementById('saveName').value = defaultName;
    document.getElementById('saveModal').classList.add('active');
    setTimeout(() => {
        const input = document.getElementById('saveName');
        input.focus();
        input.select();
    }, 50);
}

async function confirmSave() {
    const name = document.getElementById('saveName').value.trim();
    if (!name || !pendingCookies) return;

    const newAccount = {
        id:                 Date.now().toString(),
        name,
        cookies:            pendingCookies,
        localStorageData:   pendingLocalStorage   || {},
        sessionStorageData: pendingSessionStorage || {},
        indexedDBData:      pendingIndexedDB       || {},
        timestamp:          Date.now(),
    };

    accounts.push(newAccount);
    await chrome.storage.local.set({ claudeAccounts: accounts });
    pendingCookies = pendingLocalStorage = pendingSessionStorage = pendingIndexedDB = null;
    closeSaveModal();
    await loadAccounts();
    showNotification(`"${name}" saved!`);
}

function closeSaveModal() {
    pendingCookies = pendingLocalStorage = pendingSessionStorage = pendingIndexedDB = null;
    document.getElementById('saveModal').classList.remove('active');
    document.getElementById('saveName').value = '';
}

// ── Add Account (local-only clear, no server logout) ─────────────────────────
//
// Shows a confirmation modal explaining what will happen, then calls
// background.js prepareForNewAccountLogin which wipes cookies locally
// WITHOUT calling Anthropic's logout endpoint.
// The saved sessions remain alive on the server (28-day TTL).

function onAddAccount() {
    document.getElementById('addModal').classList.add('active');
}

async function confirmAddAccount() {
    closeAddModal();
    showNotification('Clearing local session…');
    await chrome.runtime.sendMessage({ action: 'prepareForNewAccountLogin' });
    window.close();
}

function closeAddModal() {
    document.getElementById('addModal').classList.remove('active');
}

// ── Switch ────────────────────────────────────────────────────────────────────

async function openAccount(accountId) {
    const account = accounts.find(a => a.id === accountId);
    if (!account) return;

    chrome.runtime.sendMessage({
        action:             'switchAccount',
        cookies:            account.cookies,
        localStorageData:   account.localStorageData   || {},
        sessionStorageData: account.sessionStorageData || {},
        indexedDBData:      account.indexedDBData      || {},
    });
    window.close();
}

// ── Edit ──────────────────────────────────────────────────────────────────────

function openEditModal(accountId) {
    editingAccountId = accountId;
    const account = accounts.find(a => a.id === accountId);
    document.getElementById('editName').value = account.name;
    document.getElementById('editModal').classList.add('active');
    setTimeout(() => {
        const i = document.getElementById('editName');
        i.focus(); i.select();
    }, 50);
}

function closeEditModal() {
    editingAccountId = null;
    document.getElementById('editModal').classList.remove('active');
}

async function saveAccountEdit() {
    const newName = document.getElementById('editName').value.trim();
    if (!newName) return;
    accounts.find(a => a.id === editingAccountId).name = newName;
    await chrome.storage.local.set({ claudeAccounts: accounts });
    await loadAccounts();
    closeEditModal();
}

// ── Delete ────────────────────────────────────────────────────────────────────

async function deleteAccount(accountId) {
    if (!confirm('Delete this saved account?')) return;
    accounts = accounts.filter(a => a.id !== accountId);
    await chrome.storage.local.set({ claudeAccounts: accounts });
    await loadAccounts();
}

// ── Notification ──────────────────────────────────────────────────────────────

function showNotification(message) {
    document.querySelectorAll('.notif').forEach(n => n.remove());
    const n = document.createElement('div');
    n.className = 'notif';
    n.textContent = message;
    n.style.cssText = `
        position:fixed; top:16px; left:50%; transform:translateX(-50%);
        background:linear-gradient(135deg,#8B5CF6,#EC4899);
        color:#fff; padding:10px 22px; border-radius:8px; font-size:13px;
        z-index:10000; box-shadow:0 4px 12px rgba(0,0,0,.3);
        white-space:nowrap; pointer-events:none;
    `;
    document.body.appendChild(n);
    setTimeout(() => n.remove(), 2500);
}