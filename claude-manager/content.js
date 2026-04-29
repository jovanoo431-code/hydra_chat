// content.js — injected at document_start on every claude.ai page
// Runs BEFORE Claude's own JavaScript so storage looks like it was always there.

(async () => {
    try {
        const result = await chrome.storage.local.get(['pendingRestore']);
        if (!result.pendingRestore) return;

        const { localStorageData, sessionStorageData, indexedDBData } = result.pendingRestore;

        // Clear flag first — prevents double-apply on reload
        await chrome.storage.local.remove(['pendingRestore']);

        // Evict SW caches from inside the new page context.
        // Even after background.js unregistered the SW in the old tab, a fresh
        // SW might have started registering during this new page's navigation.
        // Clearing caches here ensures no stale auth responses survive.
        try {
            const cacheKeys = await caches.keys();
            await Promise.all(cacheKeys.map(k => caches.delete(k)));
        } catch (_) { /* not available in all frame contexts */ }

        // ── localStorage ─────────────────────────────────────────────────────
        if (localStorageData && Object.keys(localStorageData).length > 0) {
            localStorage.clear();
            for (const [key, value] of Object.entries(localStorageData)) {
                try { localStorage.setItem(key, value); } catch (_) {}
            }
        }

        // ── sessionStorage ────────────────────────────────────────────────────
        if (sessionStorageData && Object.keys(sessionStorageData).length > 0) {
            sessionStorage.clear();
            for (const [key, value] of Object.entries(sessionStorageData)) {
                try { sessionStorage.setItem(key, value); } catch (_) {}
            }
        }

        // ── IndexedDB (async, best-effort before page JS) ────────────────────
        if (indexedDBData && Object.keys(indexedDBData).length > 0) {
            await restoreIndexedDB(indexedDBData);
        }

    } catch (e) {
        console.warn('[Claude Manager] content restore error:', e);
    }
})();

async function restoreIndexedDB(data) {
    for (const [dbName, dbInfo] of Object.entries(data)) {
        try {
            await new Promise((resolve) => {
                const req = indexedDB.open(dbName, dbInfo.version);

                req.onupgradeneeded = (e) => {
                    const db = e.target.result;
                    for (const storeName of Object.keys(dbInfo.stores)) {
                        if (!db.objectStoreNames.contains(storeName)) {
                            const meta = dbInfo.storeMeta?.[storeName];
                            db.createObjectStore(storeName, meta || { autoIncrement: true });
                        }
                    }
                };

                req.onsuccess = async (e) => {
                    const db = e.target.result;
                    for (const [storeName, entries] of Object.entries(dbInfo.stores)) {
                        if (!db.objectStoreNames.contains(storeName)) continue;
                        try {
                            const tx = db.transaction(storeName, 'readwrite');
                            const store = tx.objectStore(storeName);
                            store.clear();
                            for (const { key, value } of entries) {
                                try { store.put(value, key); } catch (_) {}
                            }
                            await new Promise(r => { tx.oncomplete = r; tx.onerror = r; });
                        } catch (_) {}
                    }
                    db.close();
                    resolve();
                };

                req.onerror = () => resolve(); // non-fatal
            });
        } catch (_) {}
    }
}