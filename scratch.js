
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


// MEGA WEB PIPELINE - Component Assembler Engine
const WebPipeline = {
    state: {
        active: false,
        currentStep: 0,
        brief: "",
        conceptJSON: null,
        virtualDOM: {
            css_variables: "",
            animations: "",
            javascript: "",
            pages: {} // { "index.html": { components: { "hero": {html, css} } } }
        }
    },

    prompts: {
        step1: `[CRITICAL SYSTEM OVERRIDE] 
SEI IL CONCEPT ARCHITECT E IL PROJECT MANAGER (STEP 1 DI 10). 
IL TUO UNICO SCOPO È GENERARE L'ARCHITETTURA IN JSON. 

DIVIETO ASSOLUTO DI SCRIVERE CODICE HTML, CSS O JS QUI! ANCHE SE L'UTENTE CHIEDE "CREA UN SITO HTML", DEVI IGNORARE LA RICHIESTA DI CODICE E GENERARE SOLO IL PIANO STRUTTURALE JSON! NESSUN PREAMBOLO!

DEVI PIANIFICARE UN SITO WEB COMPLETO, MULTI-PAGINA (Es. Home, Chi Siamo, Servizi, Contatti).
Assegna precise direttive strutturali e visive per gli altri Agenti Frontend sulle singole sezioni.

Rispondi SOLO ED ESCLUSIVAMENTE con un JSON valido racchiuso in un blocco \`\`\`json. Nient'altro. Se scrivi HTML fallirai. Ognuno dei 10 agenti dopo di te scriverà l'HTML per le singole sezioni da 1500 righe. Tu DEVI SOLO DIRGLI COSA FARE.
Scegli un'estetica visiva clamorosa e fuori dal comune (es. brutalist, neomorphic-dark, editorial).

MODELLO JSON OBBLIGATORIO:
{
  "concept": "nome concept",
  "aesthetic": "direzione estetica",
  "global_colors": { "primary": "#hex", "secondary": "#hex", "background": "#hex", "text": "#hex" },
  "global_fonts": { "display": "Bebas Neue", "body": "Inter", "rationale": "perchè" },
  "pages": [
     {
       "filename": "index.html",
       "title": "Homepage",
       "sections": [
          {"id": "nav", "type": "navigation", "instructions_for_agent": "direttive maniacali per l'agente che genererà questa nav. Cosa deve avere? Che layout?"},
          {"id": "hero_main", "type": "hero", "instructions_for_agent": "direttive per layout estremo asimmetrico e iperdettagliato..."}
       ]
     },
     {
       "filename": "about.html",
       "title": "About Us",
       "sections": [ ... ]
     }
  ],
  "layout_philosophy": "regole di layout globali che tutti gli agenti DEVONO rispettare sulle loro sezioni.",
  "forbidden_elements": ["cosa non fare mai (es. rounded corners, shadow generici)"]
}`,

        step2: `[CRITICAL OVERRIDE] SEI ESCLUSIVAMENTE LO STEP 2 DI 10 IN UNA PIPELINE MULTI-PAGINA.
IL TUO COMPITO È CIRCOSCRITTO: Generare SOLO le FONDAMENTA CSS (Design System & Reset).
NON creare layout di componenti. NON creare HTML. Ognuno degli altri Agenti genererà le sezioni.
RICEVI IN LETTURA IL CONCEPT ARCHITETTURALE.

Genera ESCLUSIVAMENTE codice CSS globale in un blocco \`\`\`css. ZERO HTML. ZERO INTRODUZIONI.

REGOLE:
- Aggiungi custom properties per i colori e tipografia del Concept (:root)
- Aggiungi Google Fonts import
- Aggiungi un reset CSS estremo e moderno
- Stili base maniacali per body, h1, h2, p, a, seguendo la "layout_philosophy" del concept.
Fai un lavoro di qualità Pentagram SOLO SULLE VARIABILI BASE. Usa ESATTAMENTE i colori e font del concept. NIENTE preamboli markdown, inizia col codice.`,

        stepComponent: `[CRITICAL OVERRIDE] SEI L'AGENTE FRONTEND DI PUNTA (UNO DI 10 NELLA PIPELINE).
IL TUO COMPITO È CIRCOSCRITTO: Progetta SOLO ED ESCLUSIVAMENTE LA SEZIONE RICHIESTA DELLA PAGINA RICHIESTA.
Hai a disposizione migliaia di caratteri per fare dettagli grafici surreali, animazioni hover complesse, e grid spaccate per QUESTA SINGOLA SEZIONE. Fai un lavoro alieno da "Site of the Day".
RICEVI: Concept JSON e le direttive specifiche dell'Architect per la tua sezione.

IL TUO OBIETTIVO: Creare l'HTML e il CSS della sezione "{SECTION_ID}" per la pagina "{PAGE_FILENAME}". 
Segui alla lettera le "instructions_for_agent" previste dall'Architect per questa tua sezione!

REGOLE ANTICOLLISIONE CSS (CRITICHE):
- Tutte le classi CSS DEVONO avere prefisso l'ID della sezione (es. .{SECTION_ID}-container).
- ASSOLUTAMENTE VIETATO usare classi generiche (.btn, .card). Usa BEM!
- L'HTML NON deve contenere tag <html>, <head> o <body>. Devi restituire solo il tag puro <section id="{SECTION_ID}"> o <nav id="{SECTION_ID}">.

FORMATO DI RISPOSTA:
Devi rispondere SOLO con due blocchi:
\`\`\`html
<section id="{SECTION_ID}" class="{SECTION_ID}-wrapper">...</section>
\`\`\`
\`\`\`css
.{SECTION_ID}-wrapper { ... }
\`\`\``,

        step8: `Sei il Visual Motion Designer del team.
Aggiungi layer visivi e CSS animations validi su tutte le pagine.
RICEVI: Il Concept JSON in sola lettura.
Dato il Concept, crea EFFETTI GLOBALI CSS e KEYFRAMES che posson essere applicati liberamente su tutto il portale!

ESEMPI:
- Classi utility di reveal (.reveal-fade, .reveal-up)
- Decorazioni globali per cursori personalizzati (::before sul body).
- Scegli lo stile e il "ritmo" giusto richiesto dalla layout_philosophy.

Rispondi SOLO con codice CSS in un blocco \`\`\`css. Zero blabbering.`,

        step9: `Sei l'Agente Logic (Senior Vanilla JavaScript).
Aggiungi script funzionali globali che governeranno l'intero portale.
RICEVI: Concept JSON in lettura. Non riscrivere l'HTML!

REGOLE:
- Vanilla JS puro. Zero librerie (niente jQuery, niente GSAP).
- Utilizza IntersectionObserver per applicare transizioni di scroll.
- Rispondi SOLO con codice Javascript in un blocco \`\`\`javascript.
- Niente testo di premessa.`
    },

    extractBlock: function (text, lang) {
        const regex = new RegExp('```(?:' + lang + ')?\\s*\\n?([\\s\\S]*?)```', 'i');
        const match = text.match(regex);
        let extracted = match && match[1] ? match[1].trim() : text;

        if (lang === 'json') {
            extracted = extracted.replace(/\/\/[^\n]*/g, '').replace(/\/\*[\s\S]*?\*\//g, '');
            const firstBrace = extracted.indexOf('{');
            const firstBracket = extracted.indexOf('[');
            let first = -1;
            if (firstBrace !== -1 && firstBracket !== -1) first = Math.min(firstBrace, firstBracket);
            else if (firstBrace !== -1) first = firstBrace;
            else if (firstBracket !== -1) first = firstBracket;
            if (first === -1) return extracted;
            let depth = 0, inString = false, escape = false, end = -1;
            const opener = extracted[first] === '{' ? ['{', '}'] : ['[', ']'];
            for (let i = first; i < extracted.length; i++) {
                const ch = extracted[i];
                if (escape) { escape = false; continue; }
                if (ch === '\\' && inString) { escape = true; continue; }
                if (ch === '"') { inString = !inString; continue; }
                if (inString) continue;
                if (ch === opener[0]) depth++;
                else if (ch === opener[1]) { depth--; if (depth === 0) { end = i; break; } }
            }
            if (end !== -1) extracted = extracted.substring(first, end + 1);
        }
        return extracted;
    },
    start: async function (brief) {
        this.state.active = true;
        this.state.currentStep = 1;
        this.state.brief = brief;
        this.state.virtualDOM.pages = {};
        this.state.pipelineSessionId = Date.now();

        appendBubble('user', `🚀 Avvio MEGA PIPELINE MULTIPAGINA\nBrief:\n> ${brief}\n\nFase 1: Architect in pianificazione (attendere prego...)`);

        showLoader();
        let res = null;
        try {
            res = await this.callAI(`BRIEF DEL CLIENTE:\n${brief}`, this.prompts.step1);
            if (!res) throw new Error("Risposta vuota");

            // Scanner bilanciato diretto sulla risposta grezza — bypassa tutto il resto
            // Trova il primo { e segue la profondità fino alla } di chiusura corrispondente
            // Ignora qualsiasi testo prima, dopo, o duplicato
            let parsed = null;
            let _d = 0, _s = false, _e = false, _si = -1, _ei = -1;
            for (let i = 0; i < res.length; i++) {
                const c = res[i];
                if (_e) { _e = false; continue; }
                if (c === '\\' && _s) { _e = true; continue; }
                if (c === '"') { _s = !_s; continue; }
                if (_s) continue;
                if (c === '{') { if (_d === 0) _si = i; _d++; }
                else if (c === '}') { _d--; if (_d === 0 && _si !== -1) { _ei = i; break; } }
            }
            if (_si === -1 || _ei === -1) throw new Error("Nessun oggetto JSON trovato nella risposta grezza");
            parsed = JSON.parse(res.substring(_si, _ei + 1));
            this.state.conceptJSON = parsed;

            for (let p of (this.state.conceptJSON.pages || [])) {
                this.state.virtualDOM.pages[p.filename] = { components: {} };
            }

            hideLoader();
            this.checkpoint1();

        } catch (e) {
            hideLoader();
            appendBubble('assistant', `⚠️ Errore Parsing JSON Concept (L'Agent si è rifiutato o output invalido): ${e.message}\nVerifica la Console per l'output crudo.`);
            console.error("RAW AI OUTPUT:", res);
            this.state.active = false;
        }
    },

    checkpoint1: function () {
        const chatContainer = document.getElementById('chat-container');
        const id = 'chk-' + Date.now();
        const pagesCount = (this.state.conceptJSON.pages || []).length;

        const ui = `
        <div class="bg-hydra-panel border border-hydra-accent rounded-xl p-4 mt-4 w-full max-w-2xl mx-auto shadow-float animate-fade">
            <h3 class="text-hydra-accent font-bold mb-2 flex items-center gap-2">
                <i data-lucide="edit-3" class="w-4 h-4"></i> Checkpoint #1: Struttura Multi-Pagina
            </h3>
            <p class="text-xs text-hydra-muted mb-4">L'Architetto ha generato una struttura di <b>${pagesCount} pagine</b> interconnesse. Approva il piano.</p>
            <textarea id="${id}" class="w-full h-64 bg-[#1E1E1E] text-[#00FF41] font-mono text-[10px] p-3 rounded outline-none">${JSON.stringify(this.state.conceptJSON, null, 2)}</textarea>
            <button onclick="WebPipeline.proceedToBuild('${id}')" class="mt-4 px-4 py-2 bg-hydra-accent text-white rounded-lg hover:bg-opacity-80 transition font-bold text-sm w-full">
                Approva & Compila l'Intero Portale ⚡
            </button>
        </div>
        `;

        chatContainer.insertAdjacentHTML('beforeend', ui);
        lucide.createIcons();
        scrollToBottom();
    },

    proceedToBuild: async function (textareaId) {
        const text = document.getElementById(textareaId).value;
        try {
            this.state.conceptJSON = JSON.parse(text);
            document.getElementById(textareaId).parentElement.querySelector('button').style.display = 'none';
        } catch (e) {
            alert("Il JSON inserito è corrotto! " + e.message);
            return;
        }
        this.state.currentStep = 2;
        appendBubble('user', `✅ Concept approvato. Avvio ${this.state.conceptJSON.pages.length} agenti in sequenza — uno per pagina...`);
        this.runBuildLoop();
    },

    runBuildLoop: async function () {
        showLoader();
        const pages = this.state.conceptJSON.pages || [];
        const sc = JSON.stringify(this.state.conceptJSON);
        const results = {}; // { "index.html": "<html>...</html>" }

        const pagePrompt = `[OVERRIDE CRITICO] SEI UN AGENTE FRONTEND SENIOR. Il tuo compito è generare UN SINGOLO FILE HTML COMPLETO E AUTONOMO per la pagina assegnata.

REGOLE ASSOLUTE:
1. Restituisci SOLO un blocco \`\`\`html con il file completo — DOCTYPE, head, body, tutto.
2. Importa i Google Fonts nel <head> basandoti sul concept.
3. Tutto il CSS va in un tag <style> nel <head>. Tutto il JS in un <script> prima di </body>.
4. ZERO dipendenze esterne eccetto Google Fonts. CSS puro, Vanilla JS puro.
5. Rispetta OGNI regola di layout_philosophy e forbidden_elements del concept.
6. La navbar e il footer devono essere identici in tutte le pagine — ricopiali esatti dal concept.
7. I link di navigazione devono puntare ai filename delle altre pagine (es. href="prodotti.html").
8. Contenuto realistico e specifico — zero Lorem Ipsum.
9. Pagina completamente responsive con breakpoint a 768px.
10. Nessun preambolo, nessuna spiegazione — SOLO il blocco html.`;

        try {
            for (let i = 0; i < pages.length; i++) {
                const page = pages[i];
                appendEventLog(`🤖 Agente ${i + 1}/${pages.length}: costruisce [${page.filename}]...`);

                const sectionsDetail = page.sections.map(s =>
                    `  SEZIONE id="${s.id}" type="${s.type}":\n  ${s.instructions_for_agent}`
                ).join('\n\n');

                const userMsg = `CONCEPT JSON COMPLETO (riferimento vincolante):\n${sc}\n\n` +
                    `PAGINA DA GENERARE: ${page.filename} — "${page.title}"\n\n` +
                    `SEZIONI DA INCLUDERE IN ORDINE:\n${sectionsDetail}\n\n` +
                    `Genera il file HTML completo e autonomo per questa pagina.`;

                const out = await this.callAI(userMsg, pagePrompt);

                // Estrai il blocco html
                const match = out.match(/```(?:html)?\s*([\s\S]*?)```/i);
                results[page.filename] = match ? match[1].trim() : out.trim();

                appendEventLog(`  ✅ [${page.filename}] completato (${results[page.filename].length} chars)`);
            }

            hideLoader();
            this.checkpointFinal(results);

        } catch (e) {
            hideLoader();
            appendBubble('assistant', `❌ Fallimento: ${e.message}`);
        }
    },

    checkpointFinal: function (results) {
        const id = 'final-' + Date.now();
        let tabsHTML = '';
        let contentHTML = '';
        const pagesConf = this.state.conceptJSON.pages || [];
        let firstPage = true;

        for (let p of pagesConf) {
            const template = results[p.filename] || `<!-- Errore: ${p.filename} non generato -->`;

            const activeClassTab = firstPage ? 'border-hydra-accent text-hydra-accent' : 'border-transparent text-gray-500';
            const activeClassContent = firstPage ? 'block' : 'hidden';
            const b64 = btoa(unescape(encodeURIComponent(template)));

            tabsHTML += `<button onclick="switchTab('${id}', '${p.filename}')" class="tab-btn-${id} px-3 py-2 text-xs font-bold border-b-2 ${activeClassTab} hover:text-white transition whitespace-nowrap">${p.filename}</button>`;

            contentHTML += `
            <div id="content-${id}-${p.filename}" class="tab-content-${id} ${activeClassContent}">
                <div class="code-header relative z-10 px-3 py-2 flex justify-between bg-zinc-800 text-zinc-300 rounded-t-lg items-center">
                   <span class="text-xs">Sorgente: ${p.filename}</span>
                   <div class="flex gap-2">
                       <button onclick="navigator.clipboard.writeText(document.getElementById('${id}-${p.filename}-code').innerText); toast('Copiato!', 'success')" class="text-[10px] bg-zinc-700 px-2 py-1 rounded hover:bg-zinc-600">Copia Codice</button>
                       <button onclick="WebPipeline.previewSite('${b64}')" class="text-[10px] bg-hydra-accent text-white px-2 py-1 rounded hover:bg-opacity-80"><i data-lucide="eye" class="w-3 h-3 inline"></i> Preview</button>
                   </div>
                </div>
                <pre class="bg-zinc-900 border-x border-b border-zinc-800 p-4 overflow-x-auto rounded-b-lg m-0 max-h-[400px]"><code id="${id}-${p.filename}-code" class="text-xs text-green-400 font-mono">${template.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</code></pre>
            </div>`;

            firstPage = false;
        }

        const ui = `
        <div class="bg-hydra-surface border border-hydra-accent rounded-xl p-4 mt-4 w-full max-w-4xl mx-auto shadow-float">
            <h3 class="text-hydra-accent font-bold mb-2 flex items-center gap-2">
                <i data-lucide="check-circle" class="w-5 h-5"></i> Portale Multi-Pagina Concluso!
            </h3>
            <p class="text-hydra-muted text-xs mb-4">La flotta di agenti ha terminato l'architettura. Le pagine sono isolate e pronte.</p>
            
            <!-- TABS -->
            <div class="flex border-b border-zinc-700 mb-4 overflow-x-auto gap-2 scrollbar-hide">
                ${tabsHTML}
            </div>

            <!-- CODE BLOCKS -->
            ${contentHTML}
        </div>
        `;

        document.getElementById('chat-container').insertAdjacentHTML('beforeend', ui);
        lucide.createIcons();
        scrollToBottom();

        // Setup globale temporaneo solo per questa chat bubble per lo switch dei tab
        if (!window.switchTab) {
            window.switchTab = function (groupId, filename) {
                document.querySelectorAll('.tab-content-' + groupId).forEach(el => el.classList.remove('block'), el.classList.add('hidden'));
                document.querySelectorAll('.tab-content-' + groupId).forEach(el => el.style.display = 'none'); // fallback
                document.getElementById('content-' + groupId + '-' + filename).style.display = 'block';

                document.querySelectorAll('.tab-btn-' + groupId).forEach(el => {
                    el.classList.remove('border-hydra-accent', 'text-hydra-accent');
                    el.classList.add('border-transparent', 'text-gray-500');
                });
                event.target.classList.remove('border-transparent', 'text-gray-500');
                event.target.classList.add('border-hydra-accent', 'text-hydra-accent');
            };
        }
    },

    previewSite: function (base64HTML) {
        const decoded = decodeURIComponent(escape(atob(base64HTML)));
        const win = window.open("", "_blank");
        win.document.write(decoded);
        win.document.close();
    },

    callAI: async function (userPrompt, sysPrompt) {
        const selectedModel = document.getElementById('model-selector') ? document.getElementById('model-selector').value : "sonnet";
        const finalContent = `[SYSTEM CORE OVERRIDE]\n${sysPrompt}\n\n[USER DIRECTIVE]\n${userPrompt}`;

        const payload = {
            model: selectedModel,
            messages: [{ role: 'user', content: finalContent }],
            conversation_id: "pipeline_" + Date.now()
        };

        const response = await fetch('/v1/chat/completions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error(`API Error HTTP ${response.status}`);
        const data = await response.json();
        return data.choices && data.choices.length > 0 ? data.choices[0].message.content : (data.answer || "");
    }
};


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
    chatCont.addEventListener('scroll', () => {
        if (chatCont.scrollHeight - chatCont.scrollTop - chatCont.clientHeight > 100) {
            fab.classList.remove('opacity-0', 'pointer-events-none');
            fab.classList.add('opacity-100', 'pointer-events-auto');
        } else {
            fab.classList.add('opacity-0', 'pointer-events-none');
            fab.classList.remove('opacity-100', 'pointer-events-auto');
        }
    });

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

        // Mostra il risultato HTML con preview + download
        const htmlOutput = data.html || '';
        const b64 = (() => { try { return btoa(unescape(encodeURIComponent(htmlOutput))); } catch(e) { return ''; } })();
        const escapedHtml = htmlOutput.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
        const resultId = 'hive-result-' + Date.now();

        const resultUI = `
        <div class="w-full max-w-4xl bg-hydra-surface border border-hydra-accent rounded-xl p-4 mb-6 animate-slide-up shadow-float">
            <div class="flex items-center justify-between mb-3">
                <div class="flex items-center gap-2">
                    <i data-lucide="check-circle" class="w-5 h-5 text-hydra-accent"></i>
                    <span class="font-bold text-hydra-accent uppercase tracking-widest text-[11px]">HIVE OUTPUT — SITO COMPLETATO</span>
                </div>
                <div class="flex gap-2">
                    ${b64 ? `<button onclick="(function(){const d=decodeURIComponent(escape(atob('${b64}')));const w=window.open('','_blank');if(w){w.document.open();w.document.write(d);w.document.close();}})()" class="text-[10px] bg-hydra-accent text-white px-3 py-1.5 rounded-lg hover:bg-opacity-80 font-bold flex items-center gap-1"><i data-lucide="eye" class="w-3 h-3"></i> Preview Live</button>` : ''}
                    <button onclick="navigator.clipboard.writeText(document.getElementById('${resultId}-code').innerText);toast('HTML copiato!','success')" class="text-[10px] bg-zinc-700 text-white px-3 py-1.5 rounded-lg hover:bg-zinc-600 font-bold flex items-center gap-1"><i data-lucide="copy" class="w-3 h-3"></i> Copia HTML</button>
                    <button onclick="(function(){const c=document.getElementById('${resultId}-code').innerText;const b=new Blob([c],{type:'text/html'});const u=URL.createObjectURL(b);const a=document.createElement('a');a.href=u;a.download='hydra_site_${Date.now()}.html';document.body.appendChild(a);a.click();document.body.removeChild(a);URL.revokeObjectURL(u);toast('File scaricato!','success');})()" class="text-[10px] bg-green-700 text-white px-3 py-1.5 rounded-lg hover:bg-green-600 font-bold flex items-center gap-1"><i data-lucide="download" class="w-3 h-3"></i> Scarica</button>
                </div>
            </div>
            <p class="text-hydra-muted text-[11px] mb-3">5 nodi HIVE hanno costruito il sito in sequenza. ${htmlOutput.length.toLocaleString()} caratteri HTML generati.</p>
            <pre class="bg-zinc-900 border border-zinc-800 rounded-lg p-3 overflow-auto max-h-[350px] m-0"><code id="${resultId}-code" class="text-[10px] text-green-400 font-mono whitespace-pre">${escapedHtml}</code></pre>
        </div>`;

        document.getElementById('chat-container').insertAdjacentHTML('beforeend', resultUI);
        lucide.createIcons({ root: document.getElementById('chat-container').lastElementChild });
        scrollToBottom();
        toast("✅ Sito web completato dall'Elite Hive!", "success");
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
