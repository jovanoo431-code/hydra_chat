// background.js
chrome.runtime.onInstalled.addListener(() => {
    console.log('Claude Account Manager installed');
});

// ── Helpers ───────────────────────────────────────────────────────────────────

function cookieUrl(cookie) {
    const domain = cookie.domain.startsWith('.') ? cookie.domain.slice(1) : cookie.domain;
    return `https://${domain}${cookie.path}`;
}

const VALID_SAMESITE = new Set(['no_restriction', 'lax', 'strict', 'unspecified']);

function buildCookieDetails(cookie) {
    const details = {
        url:      cookieUrl(cookie),
        name:     cookie.name,
        value:    cookie.value,
        path:     cookie.path,
        secure:   cookie.secure,
        httpOnly: cookie.httpOnly,
    };
    if (cookie.sameSite && VALID_SAMESITE.has(cookie.sameSite)) {
        details.sameSite = cookie.sameSite;
    }
    // Only forward expirationDate if still in the future.
    // An already-expired date causes chrome.cookies.set to silently drop the
    // cookie — which means auth cookies vanish, instant redirect to /login.
    if (cookie.expirationDate != null && cookie.expirationDate > Date.now() / 1000 + 10) {
        details.expirationDate = cookie.expirationDate;
    }
    if (cookie.domain.startsWith('.')) details.domain = cookie.domain;
    return details;
}

async function getAllCookies() {
    const [a, b] = await Promise.all([
        chrome.cookies.getAll({ domain: 'claude.ai' }),
        chrome.cookies.getAll({ domain: 'anthropic.com' }),
    ]);
    const seen = new Set();
    return [...a, ...b].filter(c => {
        const key = `${c.name}|${c.domain}`;
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
    });
}

async function wipeAllCookies() {
    const existing = await getAllCookies();
    for (const cookie of existing) {
        await chrome.cookies.remove({ url: cookieUrl(cookie), name: cookie.name });
    }
}

// Kill the SW that caches old auth state.
// Must happen BEFORE touching cookies or the SW can replay stale auth responses.
async function clearClaudeServiceWorker() {
    const claudeTabs = await chrome.tabs.query({ url: 'https://claude.ai/*' });
    if (!claudeTabs.length) return;
    try {
        await chrome.scripting.executeScript({
            target: { tabId: claudeTabs[0].id },
            func: async () => {
                const cacheKeys = await caches.keys();
                await Promise.all(cacheKeys.map(k => caches.delete(k)));
                const regs = await navigator.serviceWorker.getRegistrations();
                await Promise.all(regs.map(r => r.unregister()));
            },
        });
    } catch (e) {
        console.warn('[Claude Manager] SW clear non-fatal:', e.message);
    }
}

// ── Capture ───────────────────────────────────────────────────────────────────

async function captureAllCookies() {
    return getAllCookies();
}

// ── Switch (restore a saved account) ─────────────────────────────────────────
//
// WHY THIS WORKS — and why it breaks after a manual logout:
//
//   Anthropic sessions last 28 days (refreshed to 28 days on every page action).
//   The session cookie is a reference to a server-side session record.
//   That record is only destroyed when the user hits the claude.ai "Log out"
//   button — which fires a server-side logout endpoint.
//
//   This function NEVER calls that endpoint. It only swaps the local cookie jar.
//   From Anthropic's server, Account A's session stays alive the entire time
//   Account B's cookies are active in the browser. Switching back just sends
//   Account A's cookie again and the server recognises the live 28-day session.
//
//   ⚠ If the user clicks "Log out" inside claude.ai, Anthropic destroys that
//     session record immediately. Saved cookies become dead keys. The page loads
//     for one second (HTML arrives fine), Claude's JS fires the auth API call,
//     the server returns 401, the frontend redirects to /login. Nothing the
//     extension does can fix a server-side destroyed session.
//     → NEVER log out manually. Use "Add Account" in the extension instead.

async function switchAccount(cookies, localStorageData, sessionStorageData, indexedDBData) {
    await clearClaudeServiceWorker();
    await wipeAllCookies();

    let skipped = 0;
    for (const cookie of cookies) {
        try { await chrome.cookies.set(buildCookieDetails(cookie)); }
        catch (e) {
            skipped++;
            console.error('[Claude Manager] cookie set failed:', cookie.name, e.message);
        }
    }
    if (skipped > 0) {
        console.warn(`[Claude Manager] ${skipped} cookie(s) skipped — session may be stale`);
    }

    await chrome.storage.local.set({ pendingRestore: { localStorageData, sessionStorageData, indexedDBData } });

    // Navigate DIRECTLY to claude.ai — no about:blank middleman.
    // about:blank has a null/opaque origin; Chrome treats the next navigation as
    // cross-site and withholds SameSite=Lax/Strict cookies from the first
    // request, causing an immediate 401 → redirect to /login.
    await chrome.tabs.create({ url: 'https://claude.ai/new', active: true });
}

// ── Add Account: local-only clear, NO server logout ──────────────────────────
//
// This is the correct way to "switch" to a fresh login state so the user can
// log into a second account without destroying the first account's server session.
//
// Anthropic's server keeps Account A's session alive (28-day TTL).
// The user logs into Account B, saves it, then can switch freely between both.

async function prepareForNewAccountLogin() {
    await clearClaudeServiceWorker();
    await wipeAllCookies();
    // Nuke local storage so claude.ai doesn't auto-restore the old session
    await chrome.storage.local.remove(['pendingRestore']);
    // Open the login page — user sees it because all auth cookies are gone
    await chrome.tabs.create({ url: 'https://claude.ai/login', active: true });
}

// ── Message router ────────────────────────────────────────────────────────────

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'captureAllCookies') {
        captureAllCookies()
            .then(cookies => sendResponse({ cookies }))
            .catch(err   => sendResponse({ error: err.message }));
        return true;
    }

    if (request.action === 'switchAccount') {
        switchAccount(
            request.cookies,
            request.localStorageData   || {},
            request.sessionStorageData || {},
            request.indexedDBData      || {}
        )
            .then(() => sendResponse({ success: true }))
            .catch(err => sendResponse({ success: false, error: err.message }));
        return true;
    }

    if (request.action === 'prepareForNewAccountLogin') {
        prepareForNewAccountLogin()
            .then(() => sendResponse({ success: true }))
            .catch(err => sendResponse({ success: false, error: err.message }));
        return true;
    }
});