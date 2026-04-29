
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Inter', 'sans-serif'],
                        mono: ['Fira Code', 'monospace'],
                    },
                    colors: {
                        hydra: {
                            bg: 'var(--hydra-bg)',
                            surface: 'var(--hydra-surface)',
                            panel: 'var(--hydra-panel)',
                            border: 'var(--hydra-border)',
                            text: 'var(--hydra-text)',
                            muted: 'var(--hydra-muted)',
                            accent: 'var(--hydra-accent)',
                            accentHover: 'var(--hydra-accent-hover)',
                            sage: '#8FA392',
                        }
                    },
                    boxShadow: {
                        'soft': '0 4px 20px -2px rgba(0, 0, 0, 0.05)',
                        'float': '0 12px 32px -4px rgba(0, 0, 0, 0.15)',
                    }
                }
            }
        }
    



        // Funzione helper per aggiungere un micro-log visivo in chat senza creare intere bolle
        function appendEventLog(text) {
            const chatContainer = document.getElementById('chat-container');
            const logDiv = document.createElement('div');
            logDiv.className = "w-full max-w-xl mx-auto flex items-center justify-center gap-2 text-[10px] uppercase font-bold text-hydra-muted my-1 animate-fade tracking-wide";
            logDiv.innerHTML = `<span class="w-1.5 h-1.5 rounded-full bg-hydra-accent animate-ping"></span> ${text}`;
            chatContainer.appendChild(logDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        lucide.createIcons();

        // --- STATO GLOBALE DELL'APPLICAZIONE ---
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


            // Impostazioni di default
            settings: {
                systemPrompt: '',
                nodeCount: 3,
                roles: ['Senior Developer', 'Technical Writer', 'Security Expert']
            }
        };

        // --- INIZIALIZZAZIONE E EVENT LISTENERS ---
        window.onload = () => {
            // Carica impostazioni salvate
            const savedSettings = localStorage.getItem('hydra_settings');
            if (savedSettings) {
                const parsed = JSON.parse(savedSettings);
                AppState.settings = { ...AppState.settings, ...parsed };
                if (parsed.theme) setTheme(parsed.theme);
                if (AppState.settings.systemPrompt) {
                    document.getElementById('system-prompt-elite').value = AppState.settings.systemPrompt;
                }
            }

            // Avvia Monitoraggio Sistema
            startHeartbeatMonitor();

            // Sensore Scroll per il FAB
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

            marked.setOptions({ breaks: true, gfm: true, headerIds: false });
            loadSidebar();
            document.addEventListener('keydown', handleGlobalKeydown);
            document.getElementById('prompt-input').addEventListener('keydown', handleInputKeydown);
            document.addEventListener('click', () => document.getElementById('ctx-menu').classList.add('hidden'));
        };

        // --- ELITE MONITORING (HEARTBEAT) ---
        async function startHeartbeatMonitor() {
            setInterval(async () => {
                try {
                    const res = await fetch(`${API_BASE}/v1/status`);
                    if (res.ok) {
                        const data = await res.json();
                        updateHeartbeatUI(true);
                        const counterHeader = document.getElementById('account-counter-header');
                        const statusInput = document.getElementById('account-status-text');
                        if (counterHeader) counterHeader.innerText = `${data.accounts_ready} Account Pronti`;
                        if (statusInput) statusInput.innerText = `Account Pronti: ${data.accounts_ready}`;
                    } else {
                        updateHeartbeatUI(false);
                    }
                } catch (e) {
                    updateHeartbeatUI(false);
                }
            }, 5000);

            // Primo check immediato
            try {
                const res = await fetch(`${API_BASE}/v1/status`);
                if (res.ok) updateHeartbeatUI(true);
            } catch (e) { updateHeartbeatUI(false); }
        }

        function updateHeartbeatUI(online) {
            const pulse = document.getElementById('heartbeat-pulse');
            const text = document.getElementById('heartbeat-text');
            if (!pulse || !text) return;
            if (online) {
                pulse.className = 'w-2 h-2 rounded-full bg-green-500 animate-pulse transition-colors duration-500';
                text.innerText = 'Online';
                text.className = 'text-[10px] font-bold uppercase tracking-wider text-green-600';
            } else {
                pulse.className = 'w-2 h-2 rounded-full bg-red-500 transition-colors duration-500';
                text.innerText = 'Proxy Offline';
                text.className = 'text-[10px] font-bold uppercase tracking-wider text-red-500';
            }
        }


        // --- ACCOUNT FARMING TOOL ---
        async function farmNewAccount() {
            if (AppState.isFarming) return;

            const btn = document.getElementById('farm-btn-drawer');
            const spinner = document.getElementById('farming-spinner');
            const originalText = btn.innerHTML;

            AppState.isFarming = true;
            btn.disabled = true;
            btn.innerHTML = `<i data-lucide="loader-2" class="w-3.5 h-3.5 animate-spin"></i> Farming in corso...`;
            if (spinner) spinner.classList.remove('hidden');
            lucide.createIcons({ root: btn });

            toast("Avviata generazione di 5 nuovi account in background...", "success");

            try {
                const res = await fetch(`${API_BASE}/v1/accounts/farm`, { method: 'POST' });
                if (res.ok) {
                    const data = await res.json();
                    toast(data.message, "success");
                } else {
                    const err = await res.json();
                    toast(err.detail || "Errore durante il farming", "error");
                }
            } catch (e) {
                toast("Errore di connessione al server", "error");
            } finally {
                // Notiamo: NON resettiamo isFarming subito per evitare spamming, 
                // ma in background l'utente può continuare a usare la chat.
                // Lo sblocchiamo dopo 10 secondi per permettere nuovi ordini se desiderato.
                setTimeout(() => {
                    AppState.isFarming = false;
                    btn.disabled = false;
                    btn.innerHTML = originalText;
                    if (spinner) spinner.classList.add('hidden');
                    lucide.createIcons({ root: btn });
                }, 10000);
            }
        }

        async function checkSystemStatus() {
            try {
                const res = await fetch(`${API_BASE}/v1/status`);
                if (res.ok) {
                    const data = await res.json();
                    const counterHeader = document.getElementById('account-counter-header');
                    const statusInput = document.getElementById('account-status-text');
                    if (counterHeader) counterHeader.innerText = `${data.accounts_ready} Account Pronti`;
                    if (statusInput) statusInput.innerText = `Account Pronti: ${data.accounts_ready}`;
                }
            } catch (e) { }
        }

        function setTheme(name) {

            const themes = ['midnight', 'obsidian', 'cyber'];
            document.body.classList.remove(...themes.map(t => `theme-${t}`));
            if (name !== 'cream') {
                document.body.classList.add(`theme-${name}`);
            }
            AppState.theme = name;
            localStorage.setItem('hydra_settings', JSON.stringify({ ...AppState.settings, theme: name }));
            toast(`Tema ${name} applicato`, 'success');
        }

        function updateNodeCount(val) {
            AppState.settings.nodeCount = parseInt(val);
            const display = document.getElementById('node-count-display-drawer');
            if (display) display.innerText = val;
        }

        function saveSettings() {
            const prompt = document.getElementById('system-prompt-elite').value;
            AppState.settings.systemPrompt = prompt;
            localStorage.setItem('hydra_settings', JSON.stringify({ ...AppState.settings, theme: AppState.theme }));
            toast("Profilo Elite sincronizzato", "success");
            closeSettings();
        }

        // --- GESTIONE TASTIERA (Produttività Avanzata) ---
        function handleGlobalKeydown(e) {
            // CMD/CTRL + K per nuova chat
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                startNewChat();
            }
            // ESC per chiudere modali
            if (e.key === 'Escape') {
                closeSettings();
                document.getElementById('ctx-menu').classList.add('hidden');
            }
        }

        function handleInputKeydown(e) {
            // Invio senza Shift per mandare il messaggio
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        }

        // --- SISTEMA TOAST NOTIFICATIONS PREMIUM ---
        function toast(msg, type = 'success') {
            const zone = document.getElementById('toast-zone');
            const t = document.createElement('div');
            t.className = 'toast';

            let icon = type === 'success'
                ? `<i data-lucide="check-circle-2" class="w-5 h-5 toast-icon success"></i>`
                : `<i data-lucide="alert-circle" class="w-5 h-5 toast-icon error"></i>`;

            t.innerHTML = `${icon} <span>${msg}</span>`;
            zone.appendChild(t);
            lucide.createIcons({ root: t }); // Inizializza l'icona appena creata

            // Autodistruzione dolce
            setTimeout(() => {
                t.classList.add('closing');
                setTimeout(() => t.remove(), 300);
            }, 3500);
        }

        // --- ELITE ORCHESTRATION (TWO-PHASE FLOW) ---
        async function sendMultiAgentElite() {
            const input = document.getElementById('prompt-input');
            const prompt = input.value.trim();
            if (!prompt || AppState.isProcessing) return;

            // 1. Setup Interfaccia
            AppState.isProcessing = true;
            input.value = '';
            onInputChange(input);
            toggleWelcomeScreen(false);
            appendBubble('user', `⚡ [ANALISI ELITE]: ${prompt}`);

            // 2. Gestione Pulsanti e AbortController (PERMETTE L'ANNULLAMENTO CON IL TASTO STOP)
            document.getElementById('send-button').classList.add('hidden');
            document.getElementById('multi-button').classList.add('hidden');
            document.getElementById('stop-button').classList.remove('hidden');
            AppState.abortController = new AbortController();

            const reasoningId = appendReasoningLog("Hydra Manager (Nodo 0) sta scomponendo il task...");

            try {
                // Fix Bug: ID corretto dello slider
                const slider = document.getElementById('node-count-slider-drawer');
                const nodeCount = slider ? slider.value : AppState.settings.nodeCount;

                const selectedModel = document.getElementById('model-selector').value;
                const response = await fetch(`${API_BASE}/v1/qa/plan`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        prompt: prompt,
                        node_count: parseInt(nodeCount),
                        conversation_id: AppState.currentChatId,
                        model: selectedModel
                    }),
                    signal: AppState.abortController.signal
                });

                removeReasoningLog(reasoningId);

                if (!response.ok) {
                    const err = await response.json();
                    throw new Error(err.detail || "Errore nella pianificazione");
                }

                AppState.currentPlan = await response.json();
                renderPlanApproval(AppState.currentPlan);

            } catch (e) {
                removeReasoningLog(reasoningId);
                // Se l'utente ha premuto STOP, non mostriamo un errore rosso, chiudiamo e basta
                if (e.name !== 'AbortError') {
                    toast(e.message, "error");
                    appendBubble('assistant', `❌ **Errore Orchestrazione:** ${e.message}`);
                }
            } finally {
                // Se c'è un piano da approvare, restiamo in "isProcessing" finché non confermi.
                // Altrimenti (errore o abort), resettiamo i bottoni.
                if (!AppState.currentPlan) {
                    AppState.isProcessing = false;
                    AppState.abortController = null;
                    document.getElementById('send-button').classList.remove('hidden');
                    document.getElementById('multi-button').classList.remove('hidden');
                    document.getElementById('stop-button').classList.add('hidden');
                }
            }
        }

        function renderPlanApproval(data) {
            const container = document.getElementById('chat-container');
            const wrap = document.createElement('div');
            wrap.className = 'w-full max-w-3xl border border-hydra-accent/30 bg-hydra-accent/5 rounded-2xl p-6 mb-6 animate-slide-up shadow-float plan-card';

            let tasksHtml = data.plan.map(t => `
                <div class="flex items-start gap-3 p-3 bg-hydra-surface border border-hydra-border rounded-xl mb-2">
                    <div class="w-6 h-6 flex items-center justify-center bg-hydra-accent/10 text-hydra-accent rounded-full text-[10px] font-bold flex-shrink-0">${t.id}</div>
                    <div class="flex-1">
                        <div class="text-[10px] uppercase font-bold text-hydra-accent mb-1">${t.role || 'Worker'}</div>
                        <div class="text-sm text-hydra-text leading-relaxed">${t.task}</div>
                    </div>
                </div>
            `).join('');

            wrap.innerHTML = `
                <div class="flex items-center justify-between mb-4">
                    <div class="flex items-center gap-2">
                        <i data-lucide="clipboard-check" class="w-5 h-5 text-hydra-accent"></i>
                        <h3 class="font-bold text-hydra-text uppercase tracking-widest text-[11px]">PIANO HIVE PROPOSTO (${data.plan.length} Task)</h3>
                    </div>
                </div>
                <div class="space-y-1 mb-6">${tasksHtml}</div>
                <div class="flex gap-3">
                    <button onclick="executeApprovedPlan(this)" class="flex-1 py-3 bg-hydra-accent text-white rounded-xl font-bold text-sm hover:bg-hydra-accentHover transition-all shadow-soft flex items-center justify-center gap-2">
                        <i data-lucide="play" class="w-4 h-4 fill-current"></i> APPROVA ED ESEGUI
                    </button>
                    <button onclick="cancelPlan(this)" class="px-6 py-3 bg-hydra-bg border border-hydra-border text-hydra-muted rounded-xl font-medium text-sm hover:text-hydra-text transition-all">
                        ANNULLA
                    </button>
                </div>
            `;

            container.appendChild(wrap);
            lucide.createIcons({ root: wrap });
            scrollToBottom();
        }

        function cancelPlan(btn) {
            btn.closest('.plan-card').remove();
            AppState.currentPlan = null;
            AppState.isProcessing = false;
            AppState.abortController = null;
            document.getElementById('send-button').classList.remove('hidden');
            document.getElementById('multi-button').classList.remove('hidden');
            document.getElementById('stop-button').classList.add('hidden');
        }

        async function executeApprovedPlan(btn) {
            btn.disabled = true;
            btn.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i> ESECUZIONE IN CORSO...`;
            lucide.createIcons({ root: btn });

            // Creiamo un nuovo AbortController per la fase 2
            AppState.abortController = new AbortController();
            const reasoningId = appendReasoningLog(`Lancio di ${AppState.currentPlan.plan.length} agenti paralleli su account distinti...`);

            try {
                const selectedModel = document.getElementById('model-selector').value;
                const response = await fetch(`${API_BASE}/v1/qa/execute`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        prompt_original: AppState.currentPlan.prompt_original,
                        tasks: AppState.currentPlan.plan,
                        conversation_id: AppState.currentChatId,
                        model: selectedModel
                    }),
                    signal: AppState.abortController.signal
                });

                removeReasoningLog(reasoningId);
                btn.closest('.plan-card').remove();

                if (!response.ok) {
                    const err = await response.json();
                    throw new Error(err.detail || "Errore durante l'esecuzione parallela");
                }

                const data = await response.json();
                AppState.currentChatId = data.conversation_id;
                appendBubble('assistant', data.content);
                toast("Task paralleli completati dall'Elite Hive!", "success");
                loadSidebar();

            } catch (e) {
                removeReasoningLog(reasoningId);
                if (e.name !== 'AbortError') {
                    toast(e.message, "error");
                    appendBubble('assistant', `❌ **Errore Esecuzione Elite:** ${e.message}`);
                }
            } finally {
                AppState.currentPlan = null;
                AppState.isProcessing = false;
                AppState.abortController = null;
                document.getElementById('send-button').classList.remove('hidden');
                document.getElementById('multi-button').classList.remove('hidden');
                document.getElementById('stop-button').classList.add('hidden');
            }
        }

        // --- UI HELPERS (LOGS & SCREEN) ---
        function appendReasoningLog(text) {
            const id = 'reason-log-' + Date.now();
            const container = document.getElementById('chat-container');
            const log = document.createElement('div');
            log.id = id;
            log.className = 'w-full max-w-4xl flex items-center gap-3 px-4 py-3 bg-hydra-panel border border-hydra-border rounded-xl mb-4 animate-fade italic text-hydra-muted text-xs';
            log.innerHTML = `
                <div class="flex gap-1.5"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div>
                <span>${text}</span>
            `;
            container.appendChild(log);
            scrollToBottom();
            return id;
        }

        function removeReasoningLog(id) {
            const el = document.getElementById(id);
            if (el) el.remove();
        }

        function toggleWelcomeScreen(show) {
            const ws = document.getElementById('welcome-screen');
            if (!ws) return;
            if (show) {
                ws.style.display = 'flex';
                setTimeout(() => ws.style.opacity = '1', 50);
            } else {
                ws.style.opacity = '0';
                setTimeout(() => ws.style.display = 'none', 300);
            }
        }

        // --- GESTIONE SIDEBAR E MODALI ---
        function toggleSidebar() {
            const sb = document.getElementById('sidebar');
            const overlay = document.getElementById('sidebar-overlay');
            if (sb.classList.contains('-translate-x-full')) {
                sb.classList.remove('-translate-x-full');
                overlay.classList.remove('hidden');
                setTimeout(() => overlay.classList.remove('opacity-0'), 10);
            } else {
                sb.classList.add('-translate-x-full');
                overlay.classList.add('opacity-0');
                setTimeout(() => overlay.classList.add('hidden'), 300);
            }
        }

        function openSettings() {
            const drawer = document.getElementById('settings-drawer');
            document.getElementById('system-prompt-elite').value = AppState.settings.systemPrompt || '';
            drawer.classList.remove('translate-x-full');
        }

        function closeSettings() {
            const drawer = document.getElementById('settings-drawer');
            drawer.classList.add('translate-x-full');
        }

        function saveSettings() {
            AppState.settings.systemPrompt = document.getElementById('system-prompt-elite').value.trim();
            localStorage.setItem('hydra_settings', JSON.stringify({
                ...AppState.settings,
                theme: AppState.theme
            }));
            closeSettings();
            toast('Elite Profile aggiornato!', 'success');
        }

        // --- GESTIONE INPUT E FILE ---
        function onInputChange(el) {
            el.style.height = 'auto';
            el.style.height = Math.min(el.scrollHeight, 200) + 'px';
            document.getElementById('char-counter').innerText = el.value.length;
        }

        function setPrompt(text) {
            const input = document.getElementById('prompt-input');
            input.value = text;
            onInputChange(input);
            input.focus();
            // Scrolliamo in basso in caso la textarea si espanda
            window.scrollTo(0, document.body.scrollHeight);
        }

        function handleFileSelect(e) {
            const file = e.target.files[0];
            if (!file) return;

            AppState.selectedFile = file.name;
            const reader = new FileReader();
            reader.onload = evt => {
                const b64 = evt.target.result;
                AppState.selectedFileB64 = b64.includes(',') ? b64.split(',')[1] : b64;
            };
            reader.readAsDataURL(file);

            document.getElementById('file-name').innerText = file.name;
            const preview = document.getElementById('file-preview');
            preview.classList.remove('hidden');
        }

        function clearFile() {
            AppState.selectedFile = null;
            AppState.selectedFileB64 = null;
            document.getElementById('file-upload').value = '';
            document.getElementById('file-preview').classList.add('hidden');
        }

        // --- MOTORE DI RENDERING E FORMATTAZIONE ---
        function copyToClipboard(text) {
            navigator.clipboard.writeText(text).then(() => toast('Copiato negli appunti'));
        }

        function scrollToBottom() {
            const container = document.getElementById('chat-container');
            container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
        }

        function renderAssistantContent(bubble, text) {
            // 1. Parsing Markdown
            bubble.innerHTML = marked.parse(text);

            // 2. Applicazione Syntax Highlighting
            bubble.querySelectorAll('pre code').forEach(block => Prism.highlightElement(block));

            // 3. Iniezione Header e Pulsanti (Il tocco di classe)
            bubble.querySelectorAll('pre').forEach((pre, index) => {
                const codeEl = pre.querySelector('code');
                if (!codeEl) return;

                // Estrae il linguaggio per scriverlo nell'header
                const langMatch = codeEl.className.match(/language-(\w+)/);
                const lang = langMatch ? langMatch[1] : 'text';

                const header = document.createElement('div');
                header.className = 'code-header';
                header.innerHTML = `
                <span class="uppercase tracking-wider opacity-80">${lang}</span>
                <div class="action-btns">
                    <button onclick="copyCodeBlock(this)">
                        <i data-lucide="copy" class="w-3.5 h-3.5"></i> Copia
                    </button>
                    <button class="text-hydra-accent" onclick="downloadCodeBlock(this, ${index})">
                        <i data-lucide="download" class="w-3.5 h-3.5"></i> Salva
                    </button>
                </div>`;

                // Utilizziamo un metodo più robusto che non dipende dal parentNode diretto
                pre.insertAdjacentElement('beforebegin', header);
                lucide.createIcons({ root: header }); // Inizializza le icone
            });
        }

        function copyCodeBlock(btn) {
            const pre = btn.closest('.code-header').nextElementSibling;
            if (pre && pre.querySelector('code')) {
                copyToClipboard(pre.querySelector('code').innerText);
                // Feedback visivo sul bottone
                const originalHtml = btn.innerHTML;
                btn.innerHTML = `<i data-lucide="check" class="w-3.5 h-3.5 text-hydra-sage"></i> Fatto`;
                lucide.createIcons({ root: btn });
                setTimeout(() => {
                    btn.innerHTML = originalHtml;
                    lucide.createIcons({ root: btn });
                }, 2000);
            }
        }

        // --- CREAZIONE BOLLE DI CHAT (UI Dinamica) ---
        function appendBubble(role, text, autoScroll = true) {
            const welcomeScreen = document.getElementById('welcome-screen');
            if (welcomeScreen) {
                welcomeScreen.style.opacity = '0';
                setTimeout(() => welcomeScreen.style.display = 'none', 300);
            }

            const container = document.getElementById('chat-container');
            const wrap = document.createElement('div');
            wrap.className = `w-full max-w-4xl flex flex-col ${role === 'user' ? 'items-end' : 'items-start'} mb-6
            animate-slide-up message-row`;

            const row = document.createElement('div');
            row.className = `flex w-full ${role === 'user' ? 'justify-end' : 'justify-start'} gap-4 relative group`;

            const bubble = document.createElement('div');

            if (role === 'user') {
                // Stile Utente: Bolla compatta ed elegante
                bubble.className = `user-bubble max-w-[85%] px-5 py-3.5 text-[15px] leading-relaxed break-words`;
                bubble.innerText = text;
                row.appendChild(bubble);
            } else {
                // Stile Assistente: Flat, Document-like
                bubble.className = `w-full max-w-[calc(100%-3rem)] text-[15px] leading-relaxed markdown-body break-words`;
                renderAssistantContent(bubble, text);

                if (typeof scanForArtifacts === 'function') scanForArtifacts(bubble);

                // Icona Assistente (Singola e Corretta)
                const avatar = document.createElement('div');
                avatar.className = 'w-8 h-8 rounded-lg bg-hydra-surface border border-hydra-border flex items-center justify-center flex-shrink-0 mt-1 text-hydra-accent shadow-sm';
                avatar.innerHTML = `<i data-lucide="network" class="w-4 h-4"></i>`;

                row.appendChild(avatar);
                row.appendChild(bubble);

                // Menu Azioni Messaggio (Copia tutto)
                const actions = document.createElement('div');
                actions.className = 'msg-actions absolute -right-12 top-2 flex flex-col gap-2';
                actions.innerHTML = `
            <button onclick="copyToClipboard(this.dataset.text)" data-text="${escapeHtml(text)}"
                class="p-2 rounded-lg text-hydra-muted hover:text-hydra-accent hover:bg-hydra-surface border border-transparent hover:border-hydra-border transition-all shadow-sm bg-hydra-bg"
                title="Copia risposta">
                <i data-lucide="copy" class="w-4 h-4"></i>
            </button>
            `;
                row.appendChild(actions);
            }

            wrap.appendChild(row);
            container.appendChild(wrap);
            lucide.createIcons({ root: wrap });
            if (autoScroll) scrollToBottom();

            // Salva nella memoria locale per eventuale esportazione
            AppState.messages.push({ role, content: text });
            return { wrap, bubble };
        }

        // --- SISTEMA DI DOWNLOAD NATIVO (Bridge PyWebView) ---
        function downloadCodeBlock(btn, index) {
            const pre = btn.closest('.code-header').nextElementSibling;
            if (!pre || !pre.querySelector('code')) return;

            const codeEl = pre.querySelector('code');
            const langMatch = codeEl.className.match(/language-(\w+)/);
            const ext = langMatch ? langMatch[1] : 'txt';
            const content = codeEl.innerText;
            const filename = `hydra_artifact_${index + 1}.${ext}`;

            // Controlla se siamo dentro l'App Desktop (PyInstaller + PyWebView)
            if (window.pywebview && window.pywebview.api) {
                window.pywebview.api.save_file_dialog(filename, content).then(success => {
                    if (success) {
                        toast('File salvato sul disco!', 'success');
                    } else {
                        toast('Salvataggio annullato', 'error');
                    }
                }).catch(err => {
                    console.error(err);
                    toast('Errore API nativa', 'error');
                });
            } else {
                // Fallback classico se aperto da un normale browser
                const blob = new Blob([content], { type: 'text/plain' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url; a.download = filename;
                document.body.appendChild(a); a.click(); document.body.removeChild(a);
                URL.revokeObjectURL(url);
                toast('File scaricato (Fallback Browser)', 'success');
            }
        }

        // --- GESTIONE LOADER ANIMATO ---
        function showLoader() {
            const container = document.getElementById('chat-container');
            const wrap = document.createElement('div');
            wrap.id = 'loading-bubble';
            wrap.className = 'w-full max-w-4xl flex justify-start gap-4 mb-6 animate-fade';
            wrap.innerHTML = `
            <div
                class="w-8 h-8 rounded-lg bg-hydra-surface border border-hydra-border flex items-center justify-center flex-shrink-0 mt-1 text-hydra-muted shadow-sm">
                <i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i>
            </div>
            <div class="flex items-center gap-1.5 h-10 px-4 bg-hydra-surface border border-hydra-border rounded-xl">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
            `;
            container.appendChild(wrap);
            lucide.createIcons({ root: wrap });
            scrollToBottom();
        }

        function hideLoader() {
            const l = document.getElementById('loading-bubble');
            if (l) l.remove();
        }

        // --- MOTORE DI RETE (Comunicazione con Hydra FastAPI) ---
        function stopGeneration() {
            if (AppState.abortController) {
                AppState.abortController.abort();
                toast("Generazione interrotta dall'utente", "error");
            }
        }

        async function sendModifyCommand() {
            const input = document.getElementById('prompt-input');
            const modifyBtn = document.getElementById('modify-button');
            const stopBtn = document.getElementById('stop-button');
            const text = input.value.trim();

            if (!text) {
                toast('Errore: Devi inserire un prompt per usare lo Smart Modifier', 'error');
                return;
            }
            if (AppState.isProcessing) return;

            // Reset UI
            input.value = '';
            input.style.height = 'auto';
            document.getElementById('char-counter').innerText = '0';

            AppState.isProcessing = true;
            document.getElementById('send-button').classList.add('hidden');
            document.getElementById('multi-button').classList.add('hidden');
            if (modifyBtn) modifyBtn.classList.add('hidden');
            stopBtn.classList.remove('hidden');

            const sourceName = AppState.selectedFile ? AppState.selectedFile : "Ultimo codice in chat";
            appendBubble('user', `🪄 [SMART MODIFY: ${sourceName}]\n\n${text}`);

            const selectedModel = document.getElementById('model-selector').value;
            const payload = {
                model: selectedModel,
                messages: [{
                    role: 'user',
                    content: text
                }]
            };
            if (AppState.selectedFile) {
                payload.messages[0].file_name = AppState.selectedFile;
                payload.messages[0].file_b64 = AppState.selectedFileB64;
            }

            clearFile();

            if (AppState.currentChatId) {
                payload.conversation_id = AppState.currentChatId;
            }

            AppState.abortController = new AbortController();
            showLoader();

            try {
                const res = await fetch(API_BASE + '/v1/chat/modify', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload),
                    signal: AppState.abortController.signal
                });

                hideLoader();
                if (!res.ok) {
                    const data = await res.json();
                    toast(data.detail || 'Errore del server', 'error');
                    appendBubble('assistant', `**Errore API:** ${JSON.stringify(data)}`);
                    return;
                }

                const data = await res.json();
                appendBubble('assistant', data.choices[0].message.content);

                if (data.conversation_id && AppState.currentChatId !== data.conversation_id) {
                    AppState.currentChatId = data.conversation_id;
                    loadSidebar();
                }

            } catch (err) {
                hideLoader();
                if (err.name !== 'AbortError') {
                    toast(`Errore: ${err.message}`, 'error');
                    appendBubble('assistant', `❌ **Errore Smart Modify:** ${err.message}`);
                }
            } finally {
                AppState.isProcessing = false;
                AppState.abortController = null;
                document.getElementById('send-button').classList.remove('hidden');
                document.getElementById('multi-button').classList.remove('hidden');
                if (modifyBtn) modifyBtn.classList.remove('hidden');
                stopBtn.classList.add('hidden');
                input.focus();
            }
        }

        async function sendMessage() {
            const input = document.getElementById('prompt-input');
            const sendBtn = document.getElementById('send-button');
            const stopBtn = document.getElementById('stop-button');
            const text = input.value.trim();

            if (!text && !AppState.selectedFile) return;
            if (AppState.isProcessing) return;

            // Reset Input UI
            input.value = '';
            input.style.height = 'auto';
            document.getElementById('char-counter').innerText = '0';

            AppState.isProcessing = true;
            sendBtn.classList.add('hidden');
            stopBtn.classList.remove('hidden');

            // Formatta il messaggio per l'interfaccia
            const userText = AppState.selectedFile ? `[📦 File Allegato: ${AppState.selectedFile}]\n\n${text}` : text;
            appendBubble('user', userText);

            let finalPrompt = text || 'Analizza attentamente il file allegato ed esegui le istruzioni richieste.';
            if (AppState.settings.systemPrompt && !AppState.currentChatId) {
                finalPrompt = `[DIRETTIVA DI SISTEMA GLOBALE: ${AppState.settings.systemPrompt}]\n\n${finalPrompt}`;
            }

            const selectedModel = document.getElementById('model-selector').value;
            const payload = {
                model: selectedModel,
                messages: [{ role: 'user', content: finalPrompt }]
            };

            if (AppState.selectedFile && AppState.selectedFileB64) {
                payload.messages[0].file_name = AppState.selectedFile;
                payload.messages[0].file_b64 = AppState.selectedFileB64;
                clearFile();
            }
            if (AppState.currentChatId) {
                payload.conversation_id = AppState.currentChatId;
            }

            // ⚡ Inizializza la bolla dell'AI vuota che riempiremo in streaming
            const { wrap, bubble } = appendBubble('assistant', '...', true);
            let currentMarkdown = "";

            // Creazione WebSocket
            const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const host = API_BASE ? API_BASE.replace('http://', '').replace('https://', '') : '127.0.0.1:8000';
            const ws = new WebSocket(`${wsProtocol}//${host}/v1/chat/stream`);

            // Il pulsante stop ora chiude il WebSocket annullando la ricezione
            AppState.abortController = { abort: () => ws.close() };

            ws.onopen = () => {
                ws.send(JSON.stringify(payload));
            };

            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);

                if (data.type === "start") {
                    currentMarkdown = "";
                    bubble.innerHTML = "<div class='flex gap-1.5 opacity-50'><div class='typing-dot'></div><div class='typing-dot'></div><div class='typing-dot'></div></div>";
                }
                else if (data.type === "chunk") {
                    currentMarkdown += data.content;
                    // Renderizza il markdown parziale ad ogni pezzo nuovo
                    renderAssistantContent(bubble, currentMarkdown);
                    scrollToBottom();
                }
                else if (data.type === "done") {
                    // Generazione completata, formatta tutto alla perfezione
                    renderAssistantContent(bubble, data.content);
                    if (typeof scanForArtifacts === 'function') scanForArtifacts(bubble);

                    if (data.conversation_id && AppState.currentChatId !== data.conversation_id) {
                        AppState.currentChatId = data.conversation_id;
                        loadSidebar();
                    }
                    resetUI();
                }
                else if (data.type === "error") {
                    bubble.innerHTML = `❌ **Errore:** ${data.content}`;
                    resetUI();
                }
            };

            ws.onerror = (err) => {
                bubble.innerHTML = `❌ **Errore Critico di Rete (WebSocket)**`;
                resetUI();
            };

            ws.onclose = () => {
                resetUI();
            };

            function resetUI() {
                AppState.isProcessing = false;
                AppState.abortController = null;
                sendBtn.classList.remove('hidden');
                stopBtn.classList.add('hidden');
                input.focus();
            }
        }

        // --- GESTIONE CRONOLOGIA E SIDEBAR ---
        async function loadSidebar() {
            try {
                const res = await fetch(API_BASE + '/v1/conversations');
                AppState.conversations = await res.json();
                renderSidebar(AppState.conversations);
            } catch (err) {
                console.error("Errore fetch cronologia:", err);
                document.getElementById('conversation-list').innerHTML = `
            <div class="px-4 py-6 text-center text-sm text-hydra-muted">
                Nessuna connessione al database locale.
            </div>`;
            }
        }

        function renderSidebar(convs) {
            const list = document.getElementById('conversation-list');
            list.innerHTML = '';

            if (!convs || convs.length === 0) {
                list.innerHTML = `<div class="px-4 py-4 text-center text-sm text-hydra-muted">Nessuna chat recente</div>`;
                return;
            }

            convs.forEach(chat => {
                const isActive = AppState.currentChatId === chat.id;
                const item = document.createElement('div');
                item.className = `group w-full text-left px-3 py-2.5 rounded-xl text-[13px] transition-all flex items-center gap-3 cursor-pointer ${isActive ? 'bg-hydra-surface border border-hydra-border text-hydra-text font-medium shadow-sm' : 'border border-transparent text-hydra-muted hover:bg-hydra-surface hover:text-hydra-text'}`;

                item.innerHTML = `
            <i data-lucide="message-square" class="w-4 h-4 flex-shrink-0 ${isActive ? 'text-hydra-accent' : ''}"></i>
            <span class="truncate flex-1 tracking-wide">${chat.title}</span>
            `;
                // Click sinistro per aprire, Click destro per il menu contestuale
                item.onclick = () => selectChat(chat.id);
                item.oncontextmenu = (e) => showContextMenu(e, chat.id, chat.title);
                list.appendChild(item);
            });
            lucide.createIcons({ root: list });
        }

        // --- GESTIONE MENU CONTESTUALE (Fuori dal loop!) ---
        let contextChatId = null;

        function showContextMenu(e, id, title) {
            e.preventDefault();
            contextChatId = id;
            const menu = document.getElementById('ctx-menu');

            menu.innerHTML = `
        <div class="px-3 py-1.5 mb-1 border-b border-hydra-border text-[11px] font-semibold text-hydra-muted uppercase tracking-wider truncate max-w-[150px]">${escapeHtml(title)}</div>
        <button onclick="renameChat()" class="w-full text-left px-3 py-2 text-sm text-hydra-text hover:bg-hydra-bg transition-colors flex items-center gap-2">
            <i data-lucide="edit-2" class="w-4 h-4 text-hydra-accent"></i> Rinomina
        </button>
        <button onclick="deleteChat()" class="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors flex items-center gap-2 rounded-b-xl">
            <i data-lucide="trash-2" class="w-4 h-4"></i> Elimina
        </button>
            `;

            menu.style.left = `${e.pageX}px`;
            menu.style.top = `${e.pageY}px`;
            menu.classList.remove('hidden');
            lucide.createIcons({ root: menu });
        }

        async function deleteChat() {
            if (!contextChatId) return;
            if (confirm("Eliminare definitivamente questa chat?")) {
                try {
                    await fetch(`${API_BASE}/v1/conversations/${contextChatId}`, { method: 'DELETE' });
                    toast('Chat eliminata', 'success');
                    if (AppState.currentChatId === contextChatId) startNewChat();
                    else loadSidebar();
                } catch (e) {
                    toast('Errore durante l\'eliminazione', 'error');
                }
            }
        }

        async function renameChat() {
            if (!contextChatId) return;
            const newTitle = prompt("Nuovo nome della chat:");
            if (newTitle && newTitle.trim() !== "") {
                try {
                    await fetch(`${API_BASE}/v1/conversations/${contextChatId}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ title: newTitle.trim() })
                    });
                    loadSidebar();
                } catch (e) { toast('Errore rinominazione', 'error'); }
            }
        }

        function filterSidebar(query) {
            const q = query.toLowerCase();
            const filtered = AppState.conversations.filter(c => c.title.toLowerCase().includes(q));
            renderSidebar(filtered);
        }

        function startNewChat() {
            if (AppState.isProcessing) {
                if (!confirm("Un'operazione è in corso. Vuoi annullarla per iniziare una nuova chat?")) return;
            }

            AppState.currentChatId = null;
            AppState.messages = [];
            AppState.currentPlan = null;
            AppState.isProcessing = false;

            if (AppState.abortController) {
                AppState.abortController.abort();
                AppState.abortController = null;
            }

            const container = document.getElementById('chat-container');
            const welcome = document.getElementById('welcome-screen');

            Array.from(container.children).forEach(child => {
                if (child.id !== 'welcome-screen') child.remove();
            });

            if (welcome) {
                welcome.style.display = 'flex';
                setTimeout(() => welcome.style.opacity = '1', 50);
            }

            document.getElementById('send-button').classList.remove('hidden');
            document.getElementById('multi-button').classList.remove('hidden');
            document.getElementById('stop-button').classList.add('hidden');

            loadSidebar();
            if (window.innerWidth < 768) toggleSidebar();
            document.getElementById('prompt-input').focus();
        }

        async function selectChat(id) {
            if (AppState.currentChatId === id) return;

            if (AppState.isProcessing) {
                if (!confirm("Un'operazione Hive è in corso. Vuoi annullarla per cambiare chat?")) return;
            }

            AppState.currentChatId = id;
            AppState.messages = [];
            AppState.currentPlan = null;
            AppState.isProcessing = false;

            if (AppState.abortController) {
                AppState.abortController.abort();
                AppState.abortController = null;
            }

            const container = document.getElementById('chat-container');
            const welcome = document.getElementById('welcome-screen');

            if (welcome) {
                welcome.style.opacity = '0';
                setTimeout(() => welcome.style.display = 'none', 300);
            }

            Array.from(container.children).forEach(child => {
                if (child.id !== 'welcome-screen') child.remove();
            });

            if (window.innerWidth < 768) toggleSidebar();

            try {
                const res = await fetch(API_BASE + `/v1/conversations/${id}`);
                const msgs = await res.json();

                container.style.display = 'none';

                msgs.forEach(msg => appendBubble(msg.role, msg.content || '', false));

                container.style.display = 'flex';
                lucide.createIcons({ root: container });

                scrollToBottom();
                loadSidebar();

                document.getElementById('send-button').classList.remove('hidden');
                document.getElementById('multi-button').classList.remove('hidden');
                document.getElementById('stop-button').classList.add('hidden');
            } catch (err) {
                toast('Errore nel caricamento della chat', 'error');
            }
        }

        function exportChat() {
            if (!AppState.messages.length) {
                toast('La chat è vuota', 'error');
                return;
            }

            let md = `# Hydra Studio - Log Sessione\nData: ${new Date().toLocaleString()}\n\n---\n\n`;
            AppState.messages.forEach(m => {
                const roleName = m.role === 'user' ? '👤 Operatore' : '🤖 Hydra Engine';
                md += `### ${roleName}\n\n${m.content}\n\n---\n\n`;
            });

            // Forza il download del markdown
            const url = URL.createObjectURL(new Blob([md], { type: 'text/markdown' }));
            const a = document.createElement('a');
            a.href = url;
            a.download = `hydra_session_${Date.now()}.md`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            toast('Sessione esportata in Markdown', 'success');
        }

        // --- UTILITY ---
        function escapeHtml(s) {
            return s.replace(/'/g, "&#39;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        }

        // ==========================================
        // LOGICA HYDRA CANVAS (ARTIFACTS) & DATABASE
        // ==========================================
        function openCanvas(encodedHtml) {
            const htmlContent = decodeURIComponent(encodedHtml);
            const modal = document.getElementById('canvas-modal');
            const iframe = document.getElementById('canvas-frame');
            const container = document.getElementById('canvas-container');

            iframe.srcdoc = htmlContent;

            modal.classList.remove('hidden');
            requestAnimationFrame(() => {
                modal.classList.remove('opacity-0');
                container.classList.remove('scale-95');
            });
        }

        function closeCanvas() {
            const modal = document.getElementById('canvas-modal');
            const container = document.getElementById('canvas-container');
            const iframe = document.getElementById('canvas-frame');

            modal.classList.add('opacity-0');
            container.classList.add('scale-95');

            setTimeout(() => {
                modal.classList.add('hidden');
                iframe.srcdoc = '';
            }, 300);
        }

        function scanForArtifacts(messageElement) {
            const codeBlocks = messageElement.querySelectorAll('pre');

            codeBlocks.forEach(pre => {
                const code = pre.querySelector('code');
                if (!code) return;

                const textContent = code.innerText.trim();
                const isHtml = code.className.includes('language-html') ||
                    code.className.includes('language-xml') ||
                    textContent.startsWith('<!DOCTYPE') ||
                    textContent.startsWith('<html') ||
                    textContent.startsWith('<div');

                if (isHtml) {
                    const btnWrap = document.createElement('div');
                    btnWrap.className = 'mt-3 mb-5';

                    // CREAZIONE SICURA DEL BOTTONE IN MEMORIA (Zero bug sui click)
                    const btn = document.createElement('button');
                    btn.className = 'flex items-center gap-2 bg-[#2D2A26] hover:bg-[#4A453F] text-white px-5 py-2.5 rounded-xl text-sm font-medium transition-all shadow-[0_4px_14px_0_rgba(0,0,0,0.2)] hover:shadow-[0_6px_20px_rgba(0,0,0,0.23)] transform hover:-translate-y-0.5';
                    btn.innerHTML = `
                        <svg class="w-5 h-5 text-[#C27A63]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>
                        Renderizza Live in Hydra Canvas
                    `;

                    // Aggancio sicuro dell'azione
                    btn.onclick = () => openCanvas(encodeURIComponent(code.innerText));

                    btnWrap.appendChild(btn);
                    pre.parentNode.insertBefore(btnWrap, pre.nextSibling);
                }
            });
        }

        async function clearDatabase() {
            if (!confirm("ATTENZIONE: Sei sicuro? Questo eliminerà PER SEMPRE tutte le chat presenti nel database.")) return;
            try {
                const res = await fetch(API_BASE + '/v1/history/clear', { method: 'DELETE' });
                if (res.ok) {
                    toast("Database ripulito con successo!", "success");
                    startNewChat();
                    loadSidebar();
                } else {
                    toast("Errore durante la pulizia del DB", "error");
                }
            } catch (err) {
                toast("Impossibile connettersi all'engine", "error");
            }
        }

        // ==========================================
        // CONNESSIONE AI MOTORI MEGA PIPELINE E CODEFORGE
        // ==========================================
        window.startWebPipeline = function () {
            const input = document.getElementById('prompt-input');
            const val = input.value.trim();
            if (!val) {
                toast('Devi inserire un prompt per avviare la pipeline', 'error');
                return;
            }
            // MODIFICATO: P minuscola (Webpipeline)
            if (typeof Webpipeline === 'undefined') {
                toast('Errore: Webpipeline non caricato', 'error');
                return;
            }
            input.value = '';
            onInputChange(input);
            Webpipeline.start(val); // MODIFICATO: P minuscola
        };

        window.startCodeForge = function () {
            const input = document.getElementById('prompt-input');
            const val = input.value.trim();
            if (val.length < 10) {
                toast('Il prompt è troppo corto per CodeForge', 'error');
                return;
            }
            if (typeof CodePipeline === 'undefined') {
                toast('Errore: CodeForge non caricato', 'error');
                return;
            }
            input.value = '';
            onInputChange(input);
            CodePipeline.start(val, 'python');
        };

        window.startAndroidPipeline = function () {
            const input = document.getElementById('prompt-input');
            const val = input.value.trim();
            if (val.length < 10) {
                toast('Descrivi la tua app Android (almeno 10 caratteri)', 'error');
                return;
            }
            if (typeof MobilePipeline === 'undefined') {
                toast('Errore: AndroidForge non caricato. Verifica android_pipeline.js', 'error');
                return;
            }
            input.value = '';
            onInputChange(input);
            MobilePipeline.start(val);
        };

    