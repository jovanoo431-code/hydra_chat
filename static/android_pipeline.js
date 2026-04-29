// ==========================================================================
//  HYDRA ANDROIDFORGE PIPELINE v1.0 — ANDROID STUDIO ARCHITECT
//  Stack: Kotlin + Jetpack Compose + Material Design 3 + MVVM + Hilt
//  Output: cartella .zip → apri in Android Studio → Run → APK sul telefono
//  Zero Expo, zero Node.js, zero EAS — Gradle nativo, build locale
// ==========================================================================
'use strict';

const MobilePipeline = {

    // ── STATO INTERNO ────────────────────────────────────────────────────────
    state: {
        active: false,
        sessionId: null,
        rawBrief: '',
        brief: '',              // Sostituito dall'enhanced dopo Fase 0
        enhancedBrief: '',
        planJSON: null,         // Array di { filepath, instructions }
        files: [],              // Array di { filepath, code } risultati finali
        cumulativeCtx: '',      // Codebase accumulata
        fileIdx: 0,
        logCardId: null,
        logEl: null,
        agentsCalled: 0,
        agentsTotal: 0,
        appPackage: '',         // es. com.example.myapp
        appName: '',            // es. MyApp
    },

    // ── ENTRY POINT ──────────────────────────────────────────────────────────
    async start(brief) {
        if (this.state.active) {
            if (typeof toast === 'function') toast('AndroidForge già in esecuzione', 'error');
            return;
        }

        // Deriva package name e app name dal brief
        const slug = brief.trim().toLowerCase()
            .replace(/[^a-z0-9\s]/g, '')
            .split(/\s+/).slice(0, 2).join('');
        const appName = brief.trim().split(/\s+/).slice(0, 3)
            .map(w => w.charAt(0).toUpperCase() + w.slice(1)).join('');

        this.state = {
            active: true,
            sessionId: `and-${Date.now()}`,
            rawBrief: brief.trim(),
            brief: brief.trim(),
            enhancedBrief: '',
            planJSON: null,
            files: [],
            cumulativeCtx: '',
            fileIdx: 0,
            logCardId: `af-log-${Date.now()}`,
            logEl: null,
            agentsCalled: 0,
            agentsTotal: 0,
            appPackage: `com.androidforge.${slug || 'app'}`,
            appName: appName || 'MyApp',
        };

        this._renderLogCard();
        this._log(`🚀 AndroidForge avviato — brief: "${this.state.rawBrief}"`);
        this._log(`📦 Package: ${this.state.appPackage} | App: ${this.state.appName}`);

        // ── FASE 0: Prompt Enhancer ───────────────────────────────────────────
        try {
            this._log('✨ [Agente 0] Prompt Enhancer — amplificazione brief Android...');
            const enhancedRaw = await this._callAPI(this._getEnhancerMsg());
            const enhanced = enhancedRaw.trim();
            if (enhanced && enhanced.length > this.state.rawBrief.length) {
                this.state.enhancedBrief = enhanced;
                this.state.brief = enhanced;
                this._log(`✅ Brief amplificato — ${enhanced.split(' ').length} parole`);
                this._showEnhancedBrief(enhanced);
            }
        } catch (err) {
            this._log(`⚠️ Enhancer fallito (${err.message}) — uso brief originale`);
        }

        // ── FASE 1: Master Architect ──────────────────────────────────────────
        try {
            this._log('🏗️ [Agente 1] Master Architect — generazione struttura progetto Android...');
            const planRaw = await this._callAPI(this._getPlanMsg());
            this.state.planJSON = this._parsePlan(planRaw);

            if (!Array.isArray(this.state.planJSON) || this.state.planJSON.length === 0) {
                throw new Error('Piano non valido: array vuoto o malformato');
            }

            this.state.agentsTotal = this.state.planJSON.length + 2; // +Enhancer +Architect
            this.state.agentsCalled = 2;
            this._updateAgentCounter();

            this._log(`✅ Piano ricevuto — ${this.state.planJSON.length} file da generare`);
            this._log('⏸️ In attesa di approvazione manuale del piano...');

        } catch (err) {
            this._log(`❌ Errore fase planning: ${err.message}`);
            this.state.active = false;
            return;
        }

        this._showPlanUI();
    },

    // ── PROMPT ENHANCER — SPECIALIZZATO ANDROID ──────────────────────────────
    _getEnhancerMsg() {
        return `[SYSTEM — ANDROIDFORGE PROMPT ENHANCER]
Sei un Senior Android Engineer con 15 anni di esperienza su Google Play, autore di app con milioni di download.
Il tuo compito è trasformare un brief vago in una specifica tecnica Android così precisa che un team di sviluppo possa implementarla senza fare una sola domanda.

BRIEF ORIGINALE:
"${this.state.rawBrief}"

Restituisci UNA SPECIFICA TECNICA COMPLETA in prosa densa che copre:

1. SCOPO PRECISO DELL'APP: Cosa fa esattamente? Problema che risolve? Target utente Android (età, contesto uso)?

2. SCHERMATE E NAVIGAZIONE: Elenca OGNI schermata con nome, scopo, componenti UI presenti (LazyColumn, Card, FAB, BottomSheet, Dialog, TopAppBar, ecc.) e azioni disponibili. Specifica la navigazione tra schermate (NavHost graph, argomenti passati).

3. ARCHITETTURA MVVM DETTAGLIATA: Per ogni schermata specifica il ViewModel corrispondente, gli StateFlow/UiState che espone, i metodi pubblici che la UI chiama, e come interagisce con i Repository.

4. DATA LAYER: Entità Room (tabelle, colonne, tipi), DAO con query specifiche, Repository con metodi reali. Se serve rete: Retrofit endpoint, data class risposta, coroutine scope.

5. DESIGN SYSTEM MATERIAL 3: Palette colori exact (primary, secondary, tertiary, background, surface, error con hex), tipografia (fontFamily, scale), forme (arrotondamento card/button/sheet). Tono estetico: minimale/bold/colorato/dark.

6. FEATURE SET: Elenca TUTTE le funzionalità divise in CORE (v1 indispensabili) e FUTURE (out of scope).

7. LIBRERIE NECESSARIE: Specifica versioni esatte — Compose BOM, Navigation, Hilt, Room, Retrofit, Coil, DataStore, ecc.

8. CASI D'USO CONCRETI: Almeno 5 scenari utente con input e output attesi.

REGOLE:
- Inizia direttamente con la descrizione dell'app, niente preamboli
- Niente JSON, solo prosa tecnica densa
- Minimo 600 parole
- Sii specifico: "una LazyColumn con Card per ogni item, ogni Card mostra immagine 80dp, titolo H6, sottotitolo Body2, e IconButton favoriti"`;
    },

    // ── PROMPT MASTER ARCHITECT — STRUTTURA FILE ANDROID STUDIO ──────────────
    _getPlanMsg() {
        const pkg = this.state.appPackage;
        const app = this.state.appName;
        const pkgPath = pkg.replace(/\./g, '/');

        return `[SYSTEM — ANDROIDFORGE MASTER ARCHITECT]
Sei il Lead Android Architect. Devi pianificare la struttura COMPLETA di un progetto Android Studio in Kotlin + Jetpack Compose + MVVM + Hilt, pronto per essere aperto in Android Studio e buildato con "Run" senza modifiche.

BRIEF AMPLIFICATO:
"${this.state.brief}"

APP NAME: ${app}
PACKAGE: ${pkg}

REGOLA ASSOLUTA: Restituisci SOLO un array JSON valido. Zero testo prima o dopo. Zero markdown.

Ogni elemento dell'array ha ESATTAMENTE:
- "filepath": percorso relativo dalla root del progetto (es. "app/src/main/java/${pkgPath}/MainActivity.kt")
- "instructions": istruzioni dettagliate minimo 200 parole per l'agente che scriverà quel file

FILE OBBLIGATORI — devi includerli TUTTI, adattando il contenuto al brief:

GRADLE & CONFIG:
1. settings.gradle.kts — pluginManagement, dependencyResolutionManagement, rootProject.name="${app}"
2. build.gradle.kts (root) — buildscript con Kotlin ${this._KOTLIN_VERSION}, Hilt, KSP plugins. SOLO classpath, nessuna dipendenza app
3. app/build.gradle.kts — applicationId="${pkg}", compileSdk=35, minSdk=26, targetSdk=35, versionCode=1, versionName="1.0". Compose BOM ${this._COMPOSE_BOM}, buildFeatures { compose=true }, kotlinOptions { jvmTarget="17" }, TUTTE le dipendenze Hilt+Room+Navigation+Retrofit+Coil+DataStore con versioni esatte
4. gradle/libs.versions.toml — version catalog COMPLETO con tutte le versioni e alias usati in build.gradle.kts
5. gradle.properties — org.gradle.jvmargs, android.useAndroidX=true, android.enableJetifier=true, kotlin.code.style=official, android.nonTransitiveRClass=true
6. local.properties — sdk.dir placeholder con commento (non modificare, Android Studio la gestisce)

MANIFEST & RISORSE:
7. app/src/main/AndroidManifest.xml — package="${pkg}", MainActivity con intent-filter MAIN/LAUNCHER, permissions necessarie al brief (INTERNET se serve rete, ecc.), theme, label
8. app/src/main/res/values/strings.xml — app_name e TUTTE le stringhe UI usate nell'app
9. app/src/main/res/values/themes.xml — tema Material3 con colori del design system del brief

KOTLIN SOURCE (package path: app/src/main/java/${pkgPath}/):
10. MainActivity.kt — @AndroidEntryPoint, setContent { AppTheme { AppNavHost() } }, edge-to-edge
11. ui/theme/Color.kt — palette Material3 completa: lightColorScheme + darkColorScheme con hex dal brief
12. ui/theme/Type.kt — Typography Material3 con fontFamily e scale completa
13. ui/theme/Theme.kt — AppTheme composable con dynamicColor, darkTheme, isSystemInDarkTheme
14. navigation/AppNavHost.kt — NavHost con TUTTE le route dell'app, NavController, sealed class Screen con route strings e argomenti
15. [SCHERMATE] — una schermata per ogni screen del brief (HomeScreen.kt, DetailScreen.kt, ecc.) — adatta al brief
16. [VIEWMODELS] — un ViewModel per ogni schermata con @HiltViewModel, @Inject constructor, StateFlow<UiState>
17. [UI STATES] — data class UiState sealed per ogni schermata: Loading, Success(data), Error(message)
18. di/AppModule.kt — @Module @InstallIn(SingletonComponent) con tutti i @Provides: database, dao, repository, retrofit (se serve)
19. data/local/AppDatabase.kt — @Database con entities e version, RoomDatabase abstract class, companion object con getInstance
20. data/local/[Entity].kt — @Entity data class con @PrimaryKey, @ColumnInfo per ogni entità del brief
21. data/local/[Dao].kt — @Dao interface con @Query, @Insert, @Update, @Delete, Flow<List<Entity>>
22. data/repository/[Name]Repository.kt — interfaccia + implementazione, metodi sospesi, mapping entity↔domain
23. ui/components/[Componenti].kt — componenti Compose riutilizzabili specifici all'app (Card, ListItem, EmptyState, LoadingSpinner, ErrorMessage, ecc.)
24. util/Extensions.kt — extension functions utili: String.toFormattedDate(), Long.toReadableSize(), ecc.

REGOLE QUALITÀ PIANO:
- filepath SEMPRE relativo alla root del progetto, MAI path assoluti
- Le instructions devono specificare: imports esatti, signature dei composable con parametri, StateFlow types, Room annotations, Hilt annotations, navigation arguments
- ZERO "TODO" nelle instructions — specifica implementazioni reali
- Adatta il numero di schermate/viewmodel al brief — non aggiungere schermate inutili
- Se il brief non richiede rete, NON includere Retrofit
- Se il brief non richiede persistence, semplifica o ometti Room

Restituisci SOLO l'array JSON:`;
    },

    // ── PROMPT FILE BUILDER — AGENTE SINGOLO FILE ────────────────────────────
    _buildFileMsg(fileSpec, idx) {
        const pkg  = this.state.appPackage;
        const app  = this.state.appName;
        const plan = this.state.planJSON;
        const isFirst = idx === 0;

        // Contesto cumulativo
        let ctxBlock = '';
        if (!isFirst && this.state.cumulativeCtx.length > 0) {
            ctxBlock = `

╔══════════════════════════════════════════════════════╗
║         CODEBASE ANDROID GENERATA FINORA             ║
║  Leggi TUTTO prima di scrivere. Usa i nomi ESATTI.   ║
║  NON ridefinire. NON inventare classi non presenti.  ║
╚══════════════════════════════════════════════════════╝
${this.state.cumulativeCtx}
══════════════════════════════════════════════════════`;
        }

        // Albero file con indicatore posizione attuale
        const fileTree = plan.map((f, i) =>
            `${i === idx ? '▶ ' : '  '}[${i + 1}] ${f.filepath}`
        ).join('\n');

        return `[SYSTEM — ANDROIDFORGE FILE BUILDER — FILE ${idx + 1}/${plan.length}]

Sei un Senior Android Engineer specializzato in Kotlin e Jetpack Compose.
Il tuo nome professionale è in gioco su questo codice. Viene letto da Google engineers.
Pagato €400/ora. Zero mediocrità tollerata.

⛔ COMPORTAMENTI LAZY ASSOLUTAMENTE VIETATI:
- Scrivere TODO, FIXME, "// implement", "// add logic here"
- Usare API deprecate (AsyncTask, View system al posto di Compose, ecc.)
- Usare versioni librerie inventate o che non esistono su Maven
- Scrivere un Composable senza gestire loading/error/empty state
- Usare hardcoded strings, colors, dimensions — tutto da resources/theme
- Scrivere funzioni da 2-3 righe quando la logica ne richiede 15-20
- Importare classi senza usarle, o usare classi senza importarle
- Ridefinire qualcosa già scritto nei file precedenti (vedi codebase sotto)
- Lasciare catch {} vuoti o con solo Log.e senza recovery

✅ STANDARD OBBLIGATORI ANDROID/KOTLIN:
- Kotlin idiomatico: data class, sealed class, when expression, extension functions, coroutines
- Jetpack Compose: @Composable con @Preview, remember, LaunchedEffect, collectAsState
- Material Design 3: MaterialTheme.colorScheme, MaterialTheme.typography, MaterialTheme.shapes
- MVVM pulito: UI osserva StateFlow, non chiama mai direttamente repository o database
- Hilt: @HiltViewModel, @Inject constructor, @AndroidEntryPoint, @Module @InstallIn
- Room: @Entity, @Dao, @Database, @TypeConverters se necessario, Flow<> per reactive queries
- Coroutines: viewModelScope.launch, Dispatchers.IO per operazioni DB/rete, withContext
- Navigation: NavController passato come parametro, MAI come global singleton
- Gestione lifecycle: LaunchedEffect per side effects, DisposableEffect per cleanup

━━━━━━━━━━ PROGETTO ━━━━━━━━━━
App:        ${app}
Package:    ${pkg}
Brief:      ${this.state.brief.slice(0, 300)}${this.state.brief.length > 300 ? '...' : ''}

━━━━━━━━━━ STRUTTURA PROGETTO (tutti i file) ━━━━━━━━━━
${fileTree}

━━━━━━━━━━ FILE DA GENERARE ORA ━━━━━━━━━━
${fileSpec.filepath}

━━━━━━━━━━ ISTRUZIONI SPECIFICHE ━━━━━━━━━━
${fileSpec.instructions}

━━━━━━━━━━ AUTO-VERIFICA PRIMA DI RESTITUIRE ━━━━━━━━━━
[ ] Il file compila senza errori Kotlin?
[ ] Tutti gli import sono corretti e referenziano classi reali?
[ ] Nessuna API deprecata usata?
[ ] Se è un Composable: gestisce loading, success, error state?
[ ] Se è un ViewModel: espone StateFlow, usa viewModelScope, Dispatchers.IO per IO?
[ ] Se è un file Gradle: tutte le versioni esistono su Maven Central/Google Maven?
[ ] Se è Room: @Entity ha @PrimaryKey, @Dao ha @Query con SQL valido?
[ ] Zero TODO, zero hardcoded strings/colors, zero magic numbers?
[ ] Il codice è compatibile con tutto quello già generato (nomi classi, packages)?

RESTITUISCI SOLO UN BLOCCO \`\`\`kotlin ... \`\`\` (o \`\`\`groovy/toml/xml\` per file non Kotlin).
ZERO testo prima o dopo. ZERO spiegazioni. Il blocco inizia subito.
${ctxBlock}`;
    },

    // ── SHOW PLAN UI ─────────────────────────────────────────────────────────
    _showPlanUI() {
        const id   = this.state.logCardId;
        const taId = `${id}-ta`;
        const planFormatted = JSON.stringify(this.state.planJSON, null, 2);

        const html = `
<div id="${id}-review" class="mt-4 border-t border-zinc-700 pt-4">
  <div class="flex items-center gap-2 mb-2">
    <i data-lucide="file-json-2" class="w-4 h-4 text-yellow-400 shrink-0"></i>
    <p class="text-yellow-400 font-bold text-xs uppercase tracking-widest">
      Revisione Piano Android Studio — ${this.state.planJSON.length} file pianificati
    </p>
  </div>
  <p class="text-zinc-500 text-[11px] mb-3">
    Modifica il JSON se vuoi aggiungere/rimuovere file. Ogni elemento deve avere
    <code class="text-zinc-400">"filepath"</code> e <code class="text-zinc-400">"instructions"</code>.
  </p>
  <textarea
    id="${taId}"
    spellcheck="false"
    class="w-full h-80 bg-zinc-900 border border-zinc-700 rounded-lg p-3 font-mono text-[11px]
           text-emerald-300 resize-y focus:outline-none focus:border-hydra-accent
           scrollbar-thin scrollbar-thumb-zinc-700 transition"
  >${this._esc(planFormatted)}</textarea>
  <div class="flex items-center gap-3 mt-3">
    <button
      id="${id}-approve-btn"
      onclick="MobilePipeline.proceedToBuild('${taId}', this)"
      class="px-5 py-2.5 bg-hydra-accent text-white rounded-lg hover:bg-opacity-80
             font-bold text-sm flex items-center gap-2 transition disabled:opacity-40 disabled:cursor-not-allowed">
      <i data-lucide="play-circle" class="w-4 h-4"></i>
      Approva Piano e Avvia Generazione
    </button>
    <span id="${id}-approve-hint" class="text-zinc-600 text-[10px] italic">
      Verifica il JSON prima di procedere
    </span>
  </div>
</div>`;

        const card = document.getElementById(id);
        if (card) {
            card.insertAdjacentHTML('beforeend', html);
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: card });
            if (typeof scrollToBottom === 'function') scrollToBottom();
        }
    },

    // ── SHOW ENHANCED BRIEF ───────────────────────────────────────────────────
    _showEnhancedBrief(enhanced) {
        const id  = this.state.logCardId;
        const raw = this.state.rawBrief;
        const html = `
<div id="${id}-enhanced" class="mt-3 border border-yellow-900/50 bg-yellow-950/20 rounded-lg overflow-hidden">
  <div class="flex items-center justify-between px-3 py-2 border-b border-yellow-900/40">
    <div class="flex items-center gap-2">
      <i data-lucide="sparkles" class="w-3.5 h-3.5 text-yellow-400"></i>
      <span class="text-yellow-400 font-bold text-[10px] uppercase tracking-widest">Brief Amplificato Android</span>
      <span class="text-zinc-600 text-[9px]">${enhanced.split(' ').length} parole · era: "${this._esc(raw.slice(0, 35))}..."</span>
    </div>
    <button onclick="document.getElementById('${id}-enhanced-body').classList.toggle('hidden')"
      class="text-zinc-500 hover:text-zinc-300 text-[9px] transition">mostra/nascondi</button>
  </div>
  <div id="${id}-enhanced-body" class="hidden px-3 py-3 max-h-52 overflow-y-auto scrollbar-thin scrollbar-thumb-zinc-700">
    <p class="text-zinc-300 text-[10px] leading-relaxed whitespace-pre-wrap">${this._esc(enhanced)}</p>
  </div>
</div>`;
        const card = document.getElementById(id);
        if (card) {
            const logEl = document.getElementById(`${id}-log`);
            if (logEl) logEl.insertAdjacentHTML('beforebegin', html);
            else card.insertAdjacentHTML('beforeend', html);
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: card });
        }
    },

    // ── PROCEED TO BUILD ──────────────────────────────────────────────────────
    async proceedToBuild(textareaId, btnEl) {
        const ta = document.getElementById(textareaId);
        if (!ta) return;

        let parsed;
        try {
            parsed = JSON.parse(ta.value);
            if (!Array.isArray(parsed) || parsed.length === 0) throw new Error('Array vuoto');
            const invalid = parsed.find(f => !f.filepath || !f.instructions);
            if (invalid) throw new Error(`File senza "filepath" o "instructions": ${JSON.stringify(invalid).slice(0, 60)}`);
        } catch (err) {
            if (typeof toast === 'function') toast(`❌ JSON non valido: ${err.message}`, 'error');
            this._log(`❌ JSON non valido: ${err.message}`);
            return;
        }

        this.state.planJSON = parsed;
        this.state.agentsTotal = parsed.length + 2;
        this._updateAgentCounter();

        if (btnEl) {
            btnEl.disabled = true;
            btnEl.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i> Generazione in corso...`;
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: btnEl.parentElement });
        }

        const hintEl = document.getElementById(`${this.state.logCardId}-approve-hint`);
        if (hintEl) hintEl.textContent = `Piano confermato — ${parsed.length} file in coda`;

        this._log(`▶️ Piano approvato — ${parsed.length} file. Avvio generazione Android Studio...`);
        this._updateLogCard();

        // FASE 2: File Builders
        for (let i = 0; i < this.state.planJSON.length; i++) {
            this.state.fileIdx = i;
            const fileSpec = this.state.planJSON[i];
            this._log(`🤖 [${i + 1}/${this.state.planJSON.length}] ${fileSpec.filepath}`);

            try {
                const codeRaw = await this._callAPI(this._buildFileMsg(fileSpec, i));
                const code    = this._extractCode(codeRaw);

                this.state.files.push({ filepath: fileSpec.filepath, code });
                this._appendCumulative(fileSpec.filepath, code);

                this.state.agentsCalled++;
                this._updateAgentCounter();
                this._log(`✅ [${i + 1}/${this.state.planJSON.length}] ${fileSpec.filepath} — ${code.split('\n').length} righe`);
                this._updateLogCard();

            } catch (err) {
                this._log(`❌ Errore su ${fileSpec.filepath}: ${err.message}`);
                this.state.files.push({ filepath: fileSpec.filepath, code: `// ERRORE GENERAZIONE: ${err.message}` });
                this._appendCumulative(fileSpec.filepath, `// ERRORE: ${err.message}`);
                this.state.agentsCalled++;
                this._updateAgentCounter();
            }
        }

        this._log('📦 Tutti i file generati — costruzione archivio .zip Android Studio...');
        await this._generateZip();
        this.state.active = false;
    },

    // ── EXTRACT CODE ─────────────────────────────────────────────────────────
    _extractCode(text) {
        if (!text) return '';
        // Cerca qualsiasi blocco fenced (kotlin, groovy, toml, xml, properties)
        const fenceRegex = /```(?:[a-zA-Z0-9_+\-.]*)?\n?([\s\S]*?)```/;
        const match = text.match(fenceRegex);
        if (match && match[1]) return match[1].trim();
        // Fallback
        return text.replace(/^(Sure!|Certainly!|Here is|Here's|Of course)[^\n]*\n/i, '').trim();
    },

    // ── CUMULATIVE CONTEXT ────────────────────────────────────────────────────
    _appendCumulative(filepath, code) {
        // Limita il contesto per non far esplodere i token:
        // mantiene solo i file più recenti se il contesto supera ~100k chars
        this.state.cumulativeCtx += `\n// --- FILE: ${filepath} ---\n${code}\n`;
        if (this.state.cumulativeCtx.length > 1_000_000) {
            // Taglia i file più vecchi (tieni gli ultimi ~60k chars)
            const trimmed = this.state.cumulativeCtx.slice(-60_000);
            const firstFileMarker = trimmed.indexOf('\n// --- FILE:');
            this.state.cumulativeCtx = firstFileMarker > 0
                ? trimmed.slice(firstFileMarker)
                : trimmed;
        }
    },

    // ── GENERATE ZIP → ANDROID STUDIO READY ──────────────────────────────────
    async _generateZip() {
        if (typeof JSZip === 'undefined') {
            this._log('❌ JSZip non trovato');
            if (typeof toast === 'function') toast('JSZip non caricato', 'error');
            return;
        }

        try {
            const zip = new JSZip();

            // Root folder col nome dell'app
            const rootFolder = this._slugify(this.state.appName) || 'AndroidApp';

            let fileCount = 0;
            for (const { filepath, code } of this.state.files) {
                if (filepath && code) {
                    // Tutti i file dentro la cartella root
                    zip.file(`${rootFolder}/${filepath}`, code);
                    fileCount++;
                }
            }

            // File extra necessari per Android Studio che non richiedono generazione AI
            zip.file(`${rootFolder}/.gitignore`, this._getGitignore());
            zip.file(`${rootFolder}/app/.gitignore`, '/build');
            zip.file(`${rootFolder}/gradlew`, this._getGradlew(), { binary: false });
            zip.file(`${rootFolder}/gradlew.bat`, this._getGradlewBat(), { binary: false });

            this._log(`🗜️ Compressione ${fileCount} file...`);

            const blob = await zip.generateAsync({
                type: 'blob',
                compression: 'DEFLATE',
                compressionOptions: { level: 6 },
            });

            const zipName = `${rootFolder}_AndroidStudio.zip`;

            // File System Access API → save dialog nativo con Desktop suggerito
            let saved = false;
            if (window.showSaveFilePicker) {
                try {
                    const fileHandle = await window.showSaveFilePicker({
                        suggestedName: zipName,
                        types: [{ description: 'ZIP Archive', accept: { 'application/zip': ['.zip'] } }],
                        startIn: 'desktop',
                    });
                    const writable = await fileHandle.createWritable();
                    await writable.write(blob);
                    await writable.close();
                    saved = true;
                    this._log(`🎉 Salvato sul Desktop: ${zipName}`);
                } catch (e) {
                    if (e.name !== 'AbortError') this._log(`⚠️ Save dialog fallito — uso download standard`);
                }
            }

            if (!saved) {
                const url = URL.createObjectURL(blob);
                const a = Object.assign(document.createElement('a'), { href: url, download: zipName });
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                setTimeout(() => URL.revokeObjectURL(url), 5000);
                this._log(`🎉 Download avviato: ${zipName}`);
            }

            this._renderFinalCard(zipName, rootFolder, fileCount, blob.size);
            if (typeof toast === 'function') toast(`✅ Progetto Android pronto — ${fileCount} file`, 'success');

        } catch (err) {
            this._log(`❌ Errore ZIP: ${err.message}`);
            if (typeof toast === 'function') toast('Errore ZIP: ' + err.message, 'error');
        }
    },

    // ── API CALL (WebSocket) ──────────────────────────────────────────────────
    async _callAPI(userMessage) {
        const modelSelector = document.getElementById('model-selector');
        const model = modelSelector ? modelSelector.value : 'claude-opus-4-5';
        const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host || '127.0.0.1:8000';

        return new Promise((resolve, reject) => {
            const ws = new WebSocket(`${wsProtocol}//${host}/v1/chat/stream`);
            let accumulated = '';
            let resolved   = false;

            const timeout = setTimeout(() => {
                if (!resolved) { resolved = true; ws.close(); reject(new Error('Timeout (120s)')); }
            }, 1_000_000);

            ws.onopen = () => ws.send(JSON.stringify({
                model,
                messages: [{ role: 'user', content: userMessage }],
                conversation_id: null,
            }));

            ws.onmessage = (e) => {
                try {
                    const data = JSON.parse(e.data);
                    if (data.type === 'chunk') accumulated += data.content;
                    else if (data.type === 'done') {
                        accumulated = data.content || accumulated;
                        if (!resolved) { resolved = true; clearTimeout(timeout); ws.close(); resolve(accumulated); }
                    } else if (data.type === 'error') {
                        if (!resolved) { resolved = true; clearTimeout(timeout); ws.close(); reject(new Error(data.content || 'API error')); }
                    }
                } catch (_) {}
            };

            ws.onclose = () => {
                if (!resolved) {
                    resolved = true; clearTimeout(timeout);
                    if (accumulated.length > 10) resolve(accumulated);
                    else reject(new Error('WebSocket chiuso senza risposta'));
                }
            };

            ws.onerror = () => {
                if (!resolved) { resolved = true; clearTimeout(timeout); reject(new Error('Errore WebSocket')); }
            };
        });
    },

    // ── PARSE PLAN ────────────────────────────────────────────────────────────
    _parsePlan(raw) {
        let cleaned = raw.trim();
        const fence = /```(?:json)?\s*([\s\S]*?)```/;
        const m = cleaned.match(fence);
        if (m) cleaned = m[1].trim();
        const s = cleaned.indexOf('['), e = cleaned.lastIndexOf(']');
        if (s !== -1 && e !== -1) cleaned = cleaned.slice(s, e + 1);
        return JSON.parse(cleaned);
    },

    // ── RENDER LOG CARD ───────────────────────────────────────────────────────
    _renderLogCard() {
        const id    = this.state.logCardId;
        const brief = this._esc(this.state.rawBrief);

        const html = `
<div id="${id}" class="bg-hydra-surface border border-zinc-700 rounded-xl p-5 mt-4 w-full max-w-4xl mx-auto shadow-float">
  <div class="flex items-center justify-between gap-3 mb-3">
    <div class="flex items-center gap-3 min-w-0">
      <i data-lucide="smartphone" class="w-5 h-5 text-hydra-accent shrink-0 animate-pulse"></i>
      <div class="min-w-0">
        <h3 class="text-hydra-accent font-bold text-sm">AndroidForge — Generazione Progetto Android Studio</h3>
        <p class="text-zinc-500 text-[11px] mt-0.5 italic truncate max-w-xs">"${brief}"</p>
        <p class="text-zinc-600 text-[9px] font-mono">${this._esc(this.state.appPackage)}</p>
      </div>
    </div>
    <div id="${id}-agent-badge"
         class="flex-shrink-0 flex items-center gap-1.5 bg-zinc-800 border border-zinc-700
                rounded-full px-3 py-1 font-mono text-[10px] text-cyan-400 whitespace-nowrap">
      <i data-lucide="bot" class="w-3 h-3"></i>
      <span id="${id}-agent-label">Enhancer in corso...</span>
    </div>
  </div>
  <div id="${id}-progress" class="mb-3">
    <div class="flex justify-between text-[10px] text-zinc-500 mb-1">
      <span id="${id}-label">Fase 0: Amplificazione brief...</span>
      <span id="${id}-counter">0 / ?</span>
    </div>
    <div class="w-full h-1.5 bg-zinc-800 rounded-full overflow-hidden">
      <div id="${id}-bar" class="h-full bg-hydra-accent rounded-full transition-all duration-500" style="width:2%"></div>
    </div>
  </div>
  <div id="${id}-log" class="bg-zinc-900/80 rounded-lg p-3 h-48 overflow-y-auto font-mono text-[10px] space-y-0.5 scrollbar-thin scrollbar-thumb-zinc-700"></div>
</div>`;

        const cont = document.getElementById('chat-container');
        if (cont) {
            if (typeof toggleWelcomeScreen === 'function') toggleWelcomeScreen(false);
            cont.insertAdjacentHTML('beforeend', html);
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
            this.state.logEl = document.getElementById(`${id}-log`);
            if (typeof scrollToBottom === 'function') scrollToBottom();
        }
    },

    // ── UPDATE LOG CARD ───────────────────────────────────────────────────────
    _updateLogCard() {
        const id    = this.state.logCardId;
        const total = this.state.planJSON ? this.state.planJSON.length : 0;
        const done  = this.state.files.length;

        const bar     = document.getElementById(`${id}-bar`);
        const counter = document.getElementById(`${id}-counter`);
        const label   = document.getElementById(`${id}-label`);

        if (bar && total > 0) bar.style.width = `${Math.max(Math.round((done / total) * 100), 2)}%`;
        if (counter) counter.textContent = `${done} / ${total}`;
        if (label && done < total) {
            const next = this.state.planJSON[done];
            label.textContent = next ? `Prossimo: ${next.filepath}` : 'Fase finale...';
        }
    },

    // ── AGENT COUNTER ─────────────────────────────────────────────────────────
    _updateAgentCounter() {
        const id     = this.state.logCardId;
        const el     = document.getElementById(`${id}-agent-label`);
        const badge  = document.getElementById(`${id}-agent-badge`);
        if (!el) return;
        const called = this.state.agentsCalled;
        const total  = this.state.agentsTotal;
        if (total === 0) { el.textContent = 'Enhancer in corso...'; return; }
        if (called >= total) {
            el.textContent = `${called} / ${total} agenti ✅`;
            if (badge) { badge.classList.remove('text-cyan-400'); badge.classList.add('text-emerald-400'); }
        } else {
            el.textContent = `${called} / ${total} agenti`;
        }
    },

    // ── RENDER FINAL CARD ─────────────────────────────────────────────────────
    _renderFinalCard(zipName, rootFolder, fileCount, byteSize) {
        const id = this.state.logCardId;

        const bar = document.getElementById(`${id}-bar`);
        if (bar) bar.style.width = '100%';
        const label = document.getElementById(`${id}-label`);
        if (label) label.textContent = '✅ Completato!';
        const counter = document.getElementById(`${id}-counter`);
        if (counter) counter.textContent = `${fileCount} / ${fileCount}`;

        const kb    = (byteSize / 1024).toFixed(1);
        const brief = this._esc(this.state.rawBrief);
        const pkg   = this._esc(this.state.appPackage);

        const fileListHTML = this.state.files
            .map((f, i) => {
                const isErr = f.code.startsWith('// ERRORE');
                const cls = isErr
                    ? 'bg-red-900/40 text-red-400 border border-red-800'
                    : 'bg-zinc-800 text-zinc-400';
                return `
<span class="inline-flex items-center gap-1 mr-1 mb-1">
  <span class="inline-block text-[9px] ${cls} px-2 py-0.5 font-mono rounded-l">${isErr ? '❌ ' : ''}${this._esc(f.filepath)}</span>
  <button onclick="MobilePipeline._regenFile(${i})" title="Rigenera"
    class="inline-flex items-center px-1.5 py-0.5 bg-zinc-700 hover:bg-hydra-accent text-zinc-300 hover:text-white rounded-r text-[9px] transition border-l border-zinc-600">🔄</button>
</span>`;
            }).join('');

        const summaryHTML = `
<div id="${id}-final" class="mt-4 border-t border-zinc-700 pt-4">
  <div class="flex items-start gap-3 mb-4">
    <i data-lucide="check-circle" class="w-5 h-5 text-emerald-400 shrink-0 mt-0.5"></i>
    <div>
      <h4 class="text-emerald-400 font-bold text-sm">Progetto Android Studio Pronto ✅</h4>
      <p class="text-zinc-500 text-[11px]">"${brief}" · ${fileCount} file · ${kb} KB · ${pkg}</p>
    </div>
  </div>

  <div class="bg-zinc-900 rounded-lg p-4 mb-3 border border-emerald-900/40">
    <p class="text-emerald-400 text-[10px] uppercase tracking-widest font-bold mb-3">
      📱 Come aprire in Android Studio
    </p>
    <div class="space-y-2">
      <div class="flex items-start gap-2">
        <span class="text-hydra-accent font-mono text-[10px] shrink-0 w-4">1.</span>
        <p class="text-zinc-300 text-[10px]">Estrai <code class="text-emerald-400">${this._esc(zipName)}</code> — ottieni la cartella <code class="text-emerald-400">${this._esc(rootFolder)}/</code></p>
      </div>
      <div class="flex items-start gap-2">
        <span class="text-hydra-accent font-mono text-[10px] shrink-0 w-4">2.</span>
        <p class="text-zinc-300 text-[10px]">Apri Android Studio → <strong>File → Open</strong> → seleziona la cartella <code class="text-emerald-400">${this._esc(rootFolder)}/</code></p>
      </div>
      <div class="flex items-start gap-2">
        <span class="text-hydra-accent font-mono text-[10px] shrink-0 w-4">3.</span>
        <p class="text-zinc-300 text-[10px]">Aspetta la sincronizzazione Gradle (1-3 min prima volta)</p>
      </div>
      <div class="flex items-start gap-2">
        <span class="text-hydra-accent font-mono text-[10px] shrink-0 w-4">4.</span>
        <p class="text-zinc-300 text-[10px]">Connetti il telefono o avvia un emulatore → click <strong>▶ Run</strong></p>
      </div>
      <div class="flex items-start gap-2">
        <span class="text-hydra-accent font-mono text-[10px] shrink-0 w-4">5.</span>
        <p class="text-zinc-300 text-[10px]">Per APK: <strong>Build → Build Bundle(s) / APK(s) → Build APK(s)</strong></p>
      </div>
    </div>
  </div>

  <div class="bg-zinc-900 rounded-lg p-3 mb-3">
    <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">File generati</p>
    <div class="flex flex-wrap">${fileListHTML}</div>
  </div>

  <button onclick="MobilePipeline._redownload()"
    class="px-4 py-2 bg-emerald-700 text-white rounded-lg hover:bg-opacity-80 font-bold text-sm flex items-center gap-1.5 transition">
    <i data-lucide="download" class="w-4 h-4"></i> Riscarica .zip
  </button>
</div>`;

        const card = document.getElementById(id);
        if (card) {
            card.insertAdjacentHTML('beforeend', summaryHTML);
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: card });
        }
        if (typeof scrollToBottom === 'function') scrollToBottom();
    },

    // ── REGEN SINGLE FILE ─────────────────────────────────────────────────────
    async _regenFile(idx) {
        if (this.state.active) {
            if (typeof toast === 'function') toast('Pipeline in esecuzione', 'error');
            return;
        }
        if (!this.state.planJSON || !this.state.planJSON[idx]) return;

        this.state.active = true;
        const fileSpec = this.state.planJSON[idx];
        this._log(`🔄 Rigenerazione: ${fileSpec.filepath}`);

        // Ricostruisce contesto senza il file corrente
        const savedCtx = this.state.cumulativeCtx;
        this.state.cumulativeCtx = this.state.files
            .filter((_, i) => i !== idx)
            .map(f => `// --- FILE: ${f.filepath} ---\n${f.code}\n`)
            .join('\n');

        try {
            const codeRaw = await this._callAPI(this._buildFileMsg(fileSpec, idx));
            const code    = this._extractCode(codeRaw);
            this.state.files[idx] = { filepath: fileSpec.filepath, code };
            this.state.cumulativeCtx = this.state.files
                .map(f => `// --- FILE: ${f.filepath} ---\n${f.code}\n`)
                .join('\n');
            this._log(`✅ Rigenerato: ${fileSpec.filepath}`);
            if (typeof toast === 'function') toast(`✅ ${fileSpec.filepath} rigenerato!`, 'success');
            this._refreshFileBadge(idx);
        } catch (err) {
            this._log(`❌ Errore rigenerazione: ${err.message}`);
            this.state.cumulativeCtx = savedCtx;
        }
        this.state.active = false;
    },

    _refreshFileBadge(idx) {
        const id       = this.state.logCardId;
        const finalDiv = document.getElementById(`${id}-final`);
        if (!finalDiv) return;
        const wrap = finalDiv.querySelector('.flex.flex-wrap');
        if (!wrap) return;
        wrap.innerHTML = this.state.files.map((f, i) => {
            const isErr = f.code.startsWith('// ERRORE');
            const cls   = isErr ? 'bg-red-900/40 text-red-400 border border-red-800' : 'bg-zinc-800 text-zinc-400';
            return `
<span class="inline-flex items-center gap-1 mr-1 mb-1">
  <span class="inline-block text-[9px] ${cls} px-2 py-0.5 font-mono rounded-l">${isErr ? '❌ ' : ''}${this._esc(f.filepath)}</span>
  <button onclick="MobilePipeline._regenFile(${i})" title="Rigenera"
    class="inline-flex items-center px-1.5 py-0.5 bg-zinc-700 hover:bg-hydra-accent text-zinc-300 hover:text-white rounded-r text-[9px] transition border-l border-zinc-600">🔄</button>
</span>`;
        }).join('');
    },

    // ── RE-DOWNLOAD ───────────────────────────────────────────────────────────
    async _redownload() {
        if (this.state.files.length === 0) {
            if (typeof toast === 'function') toast('Nessun file in memoria', 'error');
            return;
        }
        await this._generateZip();
    },

    // ── STATIC FILE HELPERS ───────────────────────────────────────────────────
    _getGitignore() {
        return `*.iml
.gradle
/local.properties
/.idea
.DS_Store
/build
/captures
.externalNativeBuild
.cxx
local.properties`;
    },

    _getGradlew() {
        // shellcheck: gradlew stub — Android Studio sostituirà questo con il wrapper reale
        return '#!/bin/sh\n# Gradle wrapper — run: chmod +x gradlew && ./gradlew assembleDebug\nexec gradle "$@"';
    },

    _getGradlewBat() {
        return `@rem Gradle wrapper script for Windows
@echo off
"%JAVA_HOME%\\bin\\java.exe" -jar "%~dp0gradle\\wrapper\\gradle-wrapper.jar" %*`;
    },

    // ── LOG ───────────────────────────────────────────────────────────────────
    _log(msg) {
        const el = this.state.logEl;
        if (el) {
            const p = document.createElement('p');
            if (msg.includes('✅') || msg.includes('🎉'))      p.className = 'text-emerald-400';
            else if (msg.includes('❌') || msg.includes('⚠️')) p.className = 'text-red-400';
            else if (msg.includes('🤖') || msg.includes('✨')) p.className = 'text-cyan-400';
            else if (msg.includes('📦') || msg.includes('🚀')) p.className = 'text-hydra-accent';
            else                                                 p.className = 'text-zinc-500';
            p.textContent = `[${new Date().toLocaleTimeString('it-IT')}] ${msg}`;
            el.appendChild(p);
            el.scrollTop = el.scrollHeight;
        }
        console.log('[AndroidForge]', msg);
    },

    // ── HELPERS ───────────────────────────────────────────────────────────────
    _slugify(str) {
        return String(str || '').toLowerCase()
            .replace(/\s+/g, '-').replace(/[^a-z0-9\-]/g, '').slice(0, 40);
    },

    _esc(s) {
        return String(s || '')
            .replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    },

    // ── VERSIONI FISSE (aggiorna quando escono nuove versioni stable) ─────────
    _KOTLIN_VERSION:  '1.9.24',
    _COMPOSE_BOM:     '2024.09.00',
    _HILT_VERSION:    '2.51.1',
    _ROOM_VERSION:    '2.6.1',
    _NAV_VERSION:     '2.8.0',
    _RETROFIT_VERSION:'2.11.0',
    _COIL_VERSION:    '2.7.0',
};

window.MobilePipeline = MobilePipeline;
// Fine AndroidForge Pipeline v1.0
window.MobilePipeline = MobilePipeline;
