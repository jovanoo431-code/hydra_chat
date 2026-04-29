// ==========================================================================
//  HYDRA CODEFORGE PIPELINE v2.0 — MULTI-LANGUAGE CODE ARCHITECT
//  Architettura: 1 chiamata AI per fase → 1 file sorgente unico finale
//  Ogni agente vede TUTTO il codice degli agenti precedenti (zero duplicati)
//  Output: file sorgente singolo da 5000–8000+ righe, qualità enterprise
//  Linguaggi: Python, C, C++, JavaScript/Node, Go, Rust, Java, PHP, Ruby...
// ==========================================================================
'use strict';

const CodePipeline = {

    // ── STATO INTERNO ────────────────────────────────────────────────────────
    state: {
        active: false,
        sessionId: null,
        rawBrief: '',
        brief: '',             // brief attivo — sostituito dall'enhanced dopo Fase 0
        enhancedBrief: '',
        language: 'python',
        detectedLanguage: '',  // lingua rilevata dal brief prima che l'utente la scelga
        planJSON: null,
        accumulated: '',       // Codice accumulato da tutte le fasi precedenti
        phaseIdx: 0,
        logEl: null,
        lineTargetTotal: 0,    // target righe totale stabilito dal piano
        linesProducedSoFar: 0, // righe reali prodotte, aggiornato dopo ogni fase
    },

    // ── REGOLE PER LINGUAGGIO ─────────────────────────────────────────────────
    _LANG: {
        python: {
            label: 'Python',
            ext: '.py',
            shebang: '#!/usr/bin/env python3',
            codeBlock: 'python',
            rules: `
REGOLE PYTHON OBBLIGATORIE (PEP 8 + Enterprise):
- Type hints su OGNI firma: def process(self, data: List[Dict[str, Any]]) -> Optional[str]:
- Docstrings Google-style su ogni classe/metodo (Args: Returns: Raises: Example:)
- Dataclasses o NamedTuple per strutture dati semplici, Pydantic per validazione
- ABC (Abstract Base Classes) per ogni interfaccia pubblica
- Decorators custom per: retry con backoff esponenziale, timing, caching LRU, audit log
- Generator/Iterator per elaborazione lazy di dataset grandi (yield, yield from)
- Context managers (__enter__/__exit__) per risorse (file, connessioni, lock)
- Exception hierarchy custom: class ProjectBaseError(Exception) → specializzazioni
- logging.getLogger(__name__) in ogni modulo — MAI print() nel codice di produzione
- __all__ in ogni modulo per export esplicito e documentato
- TUTTI gli import nella Fase 1 — le fasi successive NON reimportano mai nulla
- Fase 5: if __name__ == '__main__': con argparse completo e sys.exit(main())`
        },
        c: {
            label: 'C',
            ext: '.c',
            shebang: '',
            codeBlock: 'c',
            rules: `
REGOLE C OBBLIGATORIE (C11 + Production):
- File header con tutti gli #include nella Fase 1 — fasi successive zero include
- Header guard simulato con commento sezione e forward declarations complete
- typedef struct per ogni tipo di dato — nomi in PascalCase (UserRecord, TaskQueue)
- Doxygen su ogni funzione: @brief @param @return @note @warning
- Gestione errori: enum ErrorCode + macro CHECK_ERR(err, msg) per propagazione
- Memory management esplicito: ogni malloc() documentato con il suo free()
- Function pointers per pattern Strategy e Callback (typedef void (*Handler)(void*))
- const-correctness rigorosa su ogni parametro e variabile che non viene modificata
- Macro ARRAY_SIZE, CONTAINER_OF, MIN, MAX con protezioni da doppia valutazione
- Logging multi-livello: LOG_DEBUG/INFO/WARN/ERROR con timestamp e file:line
- Fase 1: tutti gli include, typedef, enum, struct, macro, dichiarazioni forward
- Fase 5: main() con getopt_long() per parsing argomenti e gestione SIGINT/SIGTERM`
        },
        cpp: {
            label: 'C++',
            ext: '.cpp',
            shebang: '',
            codeBlock: 'cpp',
            rules: `
REGOLE C++ OBBLIGATORIE (C++17/20 + RAII):
- RAII rigoroso: risorse acquisite nel costruttore, rilasciate nel distruttore
- Smart pointers OVUNQUE: unique_ptr, shared_ptr, weak_ptr — ZERO raw new/delete
- Template con concepts (C++20) o SFINAE (C++17) per type safety a compile-time
- Namespace gerarchici: namespace Project { namespace Core { namespace Detail { } } }
- Virtual destructor su ogni base class con metodi virtuali
- std::optional<T> per valori nullable, std::variant<T...> per tipi somma
- std::expected o custom Result<T,E> per error handling funzionale
- Move semantics: ogni classe non-triviale ha copy/move constructor e operator=
- constexpr per calcoli a compile-time, noexcept dove garantito
- Commenti Doxygen /// su ogni member pubblico
- Fase 1: tutti gli include, using declarations, forward declarations, namespace
- Fase 5: main() con exception handler globale e structured error reporting`
        },
        javascript: {
            label: 'JavaScript / Node.js',
            ext: '.js',
            shebang: '#!/usr/bin/env node',
            codeBlock: 'javascript',
            rules: `
REGOLE JAVASCRIPT/NODE OBBLIGATORIE (ES2022 + Production):
- Moduli CommonJS (require/module.exports) per Node.js — coerente in tutto il file
- JSDoc /** @param @returns @throws @example */ su ogni funzione e classe
- Async/await con try/catch esplicito su OGNI await — no .catch() silenti
- Error types custom: class DatabaseError extends Error { constructor(msg, code) { ... } }
- EventEmitter per componenti event-driven con tipi di evento documentati
- Validazione input con schema custom o Joi-style all'ingresso di ogni funzione pubblica
- Immutability: const ovunque possibile, Object.freeze() su configurazioni globali
- Stream per I/O di file grandi (Readable/Writable/Transform streams)
- Worker threads per elaborazione CPU-intensive con message passing tipizzato
- Logging strutturato JSON: { level, timestamp, module, message, ...context }
- Fase 1: tutti i require(), costanti, classi base, error types, config
- Fase 5: process.argv parsing con commander-style, graceful shutdown su SIGTERM`
        },
        go: {
            label: 'Go',
            ext: '.go',
            shebang: '',
            codeBlock: 'go',
            rules: `
REGOLE GO OBBLIGATORIE (Go 1.21 + Idiomatic):
- Accept interfaces, return concrete structs — interfacce piccole e composte
- Error handling esplicito: ogni errore verificato, wrappato con fmt.Errorf("ctx: %w", err)
- Goroutines + channels per concorrenza — sync.Mutex solo se channel non appropriato
- context.Context come primo parametro di ogni funzione che fa I/O o può essere cancellata
- Defer per cleanup: defer file.Close(), defer mu.Unlock() immediatamente dopo lock
- Struct con json e yaml tags esaustivi su ogni campo: json:"field_name,omitempty"
- Table-driven tests con testify nella Fase 5 ([]struct{ name, input, expected })
- Embedding per composizione: type Server struct { *http.ServeMux; *Logger }
- init() per registrazione plugin/driver, non per logica business
- Commenti godoc: ogni tipo/funzione esportata ha commento che inizia col suo nome
- Fase 1: package main, import block, const, type, interface definitions
- Fase 5: main() con flag.Parse(), graceful shutdown con os.Signal e context.WithCancel`
        },
        rust: {
            label: 'Rust',
            ext: '.rs',
            shebang: '',
            codeBlock: 'rust',
            rules: `
REGOLE RUST OBBLIGATORIE (Rust 2021 + Idiomatic):
- Result<T, Box<dyn std::error::Error>> per error propagation con ? operator
- Ownership/borrowing rigoroso: nessun .clone() non motivato con commento
- Traits per comportamenti: impl Display, impl Debug, impl From<X> for Y
- Enum con varianti ricche per state machine: enum State { Idle, Processing(Job), Done(Result) }
- Pattern matching esaustivo con match — no wildcard _ senza commento
- Lifetimes annotati dove necessario con commento che spiega la relazione
- #[derive(Debug, Clone, PartialEq, Serialize, Deserialize)] sulle struct pubbliche
- Iterator/IntoIterator per tipi collection custom
- Commenti doc /// con esempi: /// # Examples \`\`\`rust ... \`\`\`
- mod gerarchici con pub(crate) per encapsulation intra-crate
- Fase 1: use declarations, const, type aliases, struct, enum, trait definitions
- Fase 5: fn main() -> Result<(), Box<dyn Error>> con clap per CLI`
        },
        java: {
            label: 'Java',
            ext: '.java',
            shebang: '',
            codeBlock: 'java',
            rules: `
REGOLE JAVA OBBLIGATORIE (Java 17 LTS + Enterprise):
- Tutti i file in un unico file .java con classi inner (static nested classes)
- Records Java 17 per DTO immutabili: record UserRecord(String id, String email) {}
- Sealed classes per type hierarchy chiuse: sealed interface Shape permits Circle, Rectangle
- Pattern matching instanceof: if (obj instanceof String s) { ... }
- Optional<T> per valori nullable — MAI restituire null da metodi pubblici
- Builder pattern per oggetti complessi con validazione nel build()
- Javadoc /** @param @return @throws @since */ su ogni API pubblica
- Checked exceptions per errori recuperabili, RuntimeException per programming errors
- ExecutorService + CompletableFuture per elaborazione asincrona
- Logging con SLF4J + logback pattern: private static final Logger log = LoggerFactory.getLogger(X.class)
- Fase 1: tutti gli import, interfacce, enum, classi base, utility
- Fase 5: public static void main(String[] args) con CLI parsing`
        },
        php: {
            label: 'PHP',
            ext: '.php',
            shebang: '<?php',
            codeBlock: 'php',
            rules: `
REGOLE PHP OBBLIGATORIE (PHP 8.2 + Modern):
- Strict types: declare(strict_types=1) nella Fase 1, MAI rimosso
- Named arguments e match expression per logica complessa
- Enums nativi PHP 8.1: enum Status: string { case Active = 'active'; ... }
- Readonly properties e constructor promotion: public function __construct(readonly string $name) {}
- Fibers per concorrenza cooperativa su operazioni I/O
- Union types e intersection types: function process(int|string $id): User&Countable
- Attributes PHP 8 invece di annotazioni doc: #[Route('/api', methods: ['POST'])]
- PHPDoc con typed arrays: @param array<string, User> $users
- Exception hierarchy: class AppException extends RuntimeException — specializzazioni
- PSR-3 Logger interface con implementazione custom multi-channel
- Fase 1: declare(strict_types=1), tutti gli use, interfacce, enum, classi base
- Fase 5: entry point CLI con getopt() o argv parsing manuale`
        },
        ruby: {
            label: 'Ruby',
            ext: '.rb',
            shebang: '#!/usr/bin/env ruby',
            codeBlock: 'ruby',
            rules: `
REGOLE RUBY OBBLIGATORIE (Ruby 3.2 + Idiomatic):
- Frozen string literals: # frozen_string_literal: true all'inizio (Fase 1)
- Modules come mixins per comportamenti trasversali (include Loggable, include Retryable)
- Struct e Data per value objects: Point = Data.define(:x, :y)
- Blocks/Procs/Lambdas per DSL interni fluent e composizione funzionale
- Method missing + respond_to_missing? solo con proxy documentato
- Comparable e Enumerable come mixin per tipi collection
- RDoc su ogni classe e metodo pubblico
- Exception hierarchy: class ProjectError < StandardError; class DatabaseError < ProjectError
- Lazy enumerators per dataset grandi: (1..Float::INFINITY).lazy.select { ... }.first(10)
- OptionParser per CLI nella Fase 5
- Fase 1: require, moduli mixin, classi base, error types, constants
- Fase 5: if __FILE__ == $PROGRAM_NAME block con OptionParser completo`
        },
    },

    // Linguaggi riconoscibili dall'utente → chiave normalizzata
    _normLang(raw) {
        const s = (raw || 'python').toLowerCase().trim();
        if (s.includes('c++') || s.includes('cpp')) return 'cpp';
        if (s === 'c') return 'c';
        if (s.includes('java') && !s.includes('script')) return 'java';
        if (s.includes('javascript') || s.includes('node') || s.includes('js')) return 'javascript';
        if (s.includes('go') || s === 'golang') return 'go';
        if (s.includes('rust')) return 'rust';
        if (s.includes('php')) return 'php';
        if (s.includes('ruby')) return 'ruby';
        return 'python'; // default
    },

    // ── RILEVAMENTO AUTOMATICO LINGUA DAL BRIEF ───────────────────────────────
    // Analizza keyword semantiche nel brief per inferire il linguaggio ottimale
    _detectLanguage(brief) {
        const b = brief.toLowerCase();

        // Segnali espliciti di linguaggio
        if (b.includes('rust') || b.includes('cargo') || b.includes('crate')) return 'rust';
        if (b.includes('golang') || b.includes('goroutine') || b.match(/\bgo\b.*\bservice\b/)) return 'go';
        if (b.includes('node') || b.includes('express') || b.includes('npm') || b.includes('typescript')) return 'javascript';
        if (b.includes('java') && !b.includes('javascript')) return 'java';
        if (b.includes('php') || b.includes('laravel') || b.includes('wordpress')) return 'php';
        if (b.includes('ruby') || b.includes('rails') || b.includes('gem ')) return 'ruby';
        if (b.match(/\bc\+\+\b/) || b.includes('cpp') || b.includes('cmake') || b.includes('rasterizer') || b.includes('opengl')) return 'cpp';

        // Segnali di dominio → linguaggio ottimale per quel dominio
        if (b.includes('gui') || b.includes('interfaccia grafica') || b.includes('tkinter') ||
            b.includes('pyqt') || b.includes('wxpython') || b.includes('grafica')) return 'python';
        if (b.includes('scraping') || b.includes('scraper') || b.includes('selenium') ||
            b.includes('beautifulsoup') || b.includes('playwright') || b.includes('prezzi') ||
            b.includes('offerte') || b.includes('mediaworld') || b.includes('amazon')) return 'python';
        if (b.includes('machine learning') || b.includes('ml') || b.includes('ai') ||
            b.includes('pandas') || b.includes('numpy') || b.includes('pytorch') ||
            b.includes('tensorflow') || b.includes('data science')) return 'python';
        if (b.includes('automazione') || b.includes('automation') || b.includes('bot') ||
            b.includes('script')) return 'python';
        if (b.includes('microservice') || b.includes('grpc') || b.includes('protobuf')) return 'go';
        if (b.includes('sistema operativo') || b.includes('driver') || b.includes('embedded') ||
            b.includes('kernel') || b.includes('firmware')) return 'c';
        if (b.includes('motore') || b.includes('engine') || b.includes('renderer') ||
            b.includes('game') || b.includes('grafico 3d')) return 'cpp';

        return 'python'; // default sicuro e più versatile
    },

    // ── PROMPT ENHANCER SPECIALIZZATO PER SOFTWARE ────────────────────────────
    _getEnhancerMsg(rawBrief, langLabel) {
        return `[SYSTEM — CODEFORGE PROMPT ENHANCER — SOFTWARE SPECIFICATION AGENT]
Sei un Senior Software Architect con 20 anni di esperienza. Il tuo compito è trasformare una richiesta vaga in una specifica tecnica così precisa che un team di sviluppo senior possa implementarla senza fare una sola domanda.

BRIEF ORIGINALE:
"${rawBrief}"

LINGUAGGIO TARGET: ${langLabel}

ANALIZZA il brief e restituisci UNA SPECIFICA TECNICA COMPLETA in prosa densa. Copri TUTTI questi aspetti, inferendoli intelligentemente:

SCOPO E DOMINIO PRECISO: Cosa fa esattamente il software? Qual è il problema specifico che risolve? Chi lo usa e in quale contesto d'uso reale?

TIPO DI OUTPUT REALE: Determina cosa deve ESSERE il software — NON assumere che sia sempre una CLI. Può essere: un'applicazione con GUI desktop (tkinter/PyQt/wx), uno scraper con interfaccia grafica, un'API REST/GraphQL, una libreria importabile, un demone background, un tool interattivo con TUI (rich/textual), un'app web locale con Flask/FastAPI + HTML, un bot, un sistema di automazione con scheduler. Specifica esattamente.

COMPONENTI TECNICI CONCRETI: Elenca le classi/moduli principali con i loro metodi chiave. Sii specifico: "classe ProductScraper con metodi fetch_page(url), parse_listings(html), filter_by_price(max_price), save_results(format)" — non "un modulo per lo scraping".

LIBRERIE E DIPENDENZE: Specifica le librerie esatte da usare per ogni componente (es: requests + BeautifulSoup4 per scraping, tkinter per GUI, sqlite3 per storage, apscheduler per scheduling).

FLUSSO UTENTE REALE: Descrivi come l'utente interagisce col software passo per passo. Se ha una GUI: quali finestre, bottoni, campi, tabelle, menu. Se è uno scraper: cosa vede durante l'esecuzione, come vengono mostrati i risultati.

DATI E STORAGE: Quali dati gestisce, in che formato, dove li salva (SQLite, JSON, CSV, memoria), quali query o operazioni sui dati.

CASI D'USO CONCRETI: Almeno 5 scenari reali d'uso con input e output attesi specifici al dominio.

COMPLESSITÀ TECNICA NON BANALE: Identifica le sfide tecniche reali (gestione rate limiting, parsing HTML variabile, aggiornamento UI in thread separato, gestione errori di rete, cache risultati, ecc.).

REGOLE ASSOLUTE:
- Inizia DIRETTAMENTE con la descrizione del software, senza preamboli
- NON restituire JSON, solo prosa tecnica densa
- NON suggerire CLI se il brief richiede GUI o applicazione interattiva
- Minimo 500 parole — ogni parola deve ridurre l'ambiguità per chi scriverà il codice
- Inferisci con intelligenza: "cerca offerte su MediaWorld" → GUI con tabella risultati, filtri prezzo, notifiche, aggiornamento automatico, export CSV`;
    },

    // ── PROMPT PLAN MAKER ────────────────────────────────────────────────────
    _getPlanMsg(brief, langKey) {
        const L = this._LANG[langKey] || this._LANG.python;

        return `[SYSTEM CORE OVERRIDE — CODEFORGE MASTER ARCHITECT v2.0]
Sei il Lead Architect di un team senior. Stai progettando un sistema software REALE in ${L.label}.
Qualità richiesta: codice enterprise da centinaia di migliaia di euro di valore.

REGOLA ASSOLUTA: Rispondi SOLO con un blocco json valido tra i delimitatori. Zero testo prima o dopo.

BRIEF DEL PROGETTO (già elaborato da un Software Architect senior):
"${brief}"

LINGUAGGIO TARGET: ${L.label}

━━━━━━━━━━ STEP 1: ANALISI TIPO DI SOFTWARE ━━━━━━━━━━
Prima di pianificare, determina ESATTAMENTE cosa deve essere questo software.
NON assumere che sia sempre una CLI. Analizza il brief e scegli il tipo corretto:

- GUI_APP → applicazione desktop con interfaccia grafica (tkinter, PyQt6, wx, ecc.)
- SCRAPER_WITH_GUI → scraper/crawler con interfaccia grafica per mostrare risultati
- WEB_APP → applicazione web locale (Flask/FastAPI + template HTML serviti localmente)
- API_SERVICE → servizio REST/GraphQL senza UI (ma con documentazione e test HTTP)
- LIBRARY → libreria importabile con API pubblica e documentazione
- DAEMON → processo background con scheduler, queue, worker threads
- TUI_APP → applicazione terminal interattiva con rich/textual/curses
- CLI_TOOL → solo se il brief richiede ESPLICITAMENTE uno strumento da riga di comando
- AUTOMATION → bot, automazione di processi, integration pipeline

Il campo "output_type" nel JSON DEVE riflettere questa analisi. Il codice generato deve
corrispondere al tipo scelto — una GUI_APP deve avere finestre reali, non print().

━━━━━━━━━━ STEP 2: FASI DINAMICHE ━━━━━━━━━━
NON usare sempre 5 fasi. Usa QUANTE FASI SERVONO per il progetto specifico:
- Progetti semplici (script avanzato, tool piccolo): 3 fasi
- Progetti medi (scraper con GUI, API service): 4-5 fasi
- Progetti complessi (sistema multi-componente, motore, framework): 6-8 fasi

Per ogni fase, il campo "line_target" deve essere ONESTO — quante righe servono DAVVERO
per implementare quei componenti bene, non un numero fisso. Può variare da 400 a 2000 per fase.
Conta come target la complessità reale: una GUI con 10 widget + event handlers + threading
vale 800-1200 righe; un data layer con ORM custom vale 600-900 righe.

━━━━━━━━━━ STEP 3: STRUTTURA FASI OBBLIGATORIA ━━━━━━━━━━
La PRIMA FASE deve sempre contenere:
- Tutti gli import (questa è l'unica fase che li scrive)
- Costanti globali e configurazione
- Tipi base, dataclass, enum
- Sistema di logging
- Classi base/astratte

Le FASI INTERMEDIE implementano i componenti reali del tipo di software scelto.
Per una GUI_APP: una fase per il layout e i widget, una per la logica business, ecc.
Per uno SCRAPER: una fase per il motore di scraping, una per il parser, ecc.

L'ULTIMA FASE deve sempre contenere:
- Integrazione e orchestrazione di tutti i componenti
- Suite di test reali (minimo 10 test con dati del dominio)
- Entry point principale adatto al tipo scelto:
  * GUI_APP/SCRAPER_WITH_GUI → if __name__ == '__main__': avvia la finestra principale
  * WEB_APP → app.run() con configurazione host/port/debug
  * LIBRARY → esempi d'uso nella sezione __main__
  * DAEMON → loop principale con graceful shutdown
  * NON forzare argparse/CLI se il tipo non è CLI_TOOL

\`\`\`json
{
  "project_name": "nome_progetto_in_snake_case",
  "language": "${langKey}",
  "file_extension": "${L.ext}",
  "shebang": "${L.shebang}",
  "output_type": "GUI_APP|SCRAPER_WITH_GUI|WEB_APP|API_SERVICE|LIBRARY|DAEMON|TUI_APP|CLI_TOOL|AUTOMATION",
  "project_purpose": "descrizione tecnica PRECISA: cosa fa, target users, use cases principali",
  "complexity_justification": "perché richiede questo numero di fasi e queste righe di codice",
  "architecture_pattern": "nome pattern con motivazione tecnica",
  "tech_decisions": [
    "libreria X perché Y (es: BeautifulSoup4 perché parser HTML robusto con selettori CSS)",
    "tkinter perché incluso in stdlib, zero dipendenze extra per GUI desktop",
    "SQLite + sqlite3 perché storage locale senza server"
  ],
  "forbidden_patterns": [
    "anti-pattern specifico al tipo di output scelto",
    "God class con più di 500 righe",
    "magic numbers senza costante denominata",
    "catch generico senza logging e re-raise",
    "GUI blocking: operazioni lente nel thread principale invece di threading/asyncio",
    "hardcode URL/selettori CSS senza costanti configurabili"
  ],
  "unique_signatures": [
    "firma architetturale distintiva 1",
    "firma architetturale distintiva 2",
    "firma architetturale distintiva 3"
  ],
  "phases": [
    {
      "id": "foundation",
      "title": "Foundation — Import, Config, Tipi Base, Logging",
      "line_target": 600,
      "components": [
        "ComponenteConcreto1 — descrizione con metodi chiave reali",
        "ComponenteConcreto2"
      ],
      "instructions_for_agent": "ISTRUZIONI DETTAGLIATE MINIMO 300 PAROLE: specifica ogni classe con tutti i metodi e firme, ogni tipo con campi. Descrivi implementazioni reali. Specifica le interazioni tra componenti. Per GUI: specifica il layout esatto, i widget, gli event handler. Per scraper: specifica i selettori CSS/XPath, la struttura dati dei risultati."
    }
  ]
}
\`\`\``;
    },

    // ── BUILD PHASE MESSAGE ───────────────────────────────────────────────────
    _buildPhaseMsg(plan, phase, phaseIdx, phases, accumulated) {
        const isFirst = phaseIdx === 0;
        const isLast = phaseIdx === phases.length - 1;
        const langKey = this._normLang(plan.language);
        const L = this._LANG[langKey] || this._LANG.python;

        const forbidden = (plan.forbidden_patterns || []).join('\n- ');
        const sigs = (plan.unique_signatures || []).join('\n• ');
        const components = (phase.components || []).map((c, i) => `${i + 1}. ${c}`).join('\n');
        const techDecisions = (plan.tech_decisions || []).map(d => `• ${d}`).join('\n');

        const otherPhases = phases
            .map((p, i) => `  Fase ${i + 1} "${p.id}" — ${p.title}${i === phaseIdx ? '  ◄ FASE ATTUALE' : ''}`)
            .join('\n');

        // Context block — passato intero senza tagli
        let ctxBlock = '';
        if (!isFirst && accumulated.length > 0) {
            ctxBlock = `
\n═══════════════════════════════════════════════════════════
CODICE ACCUMULATO DALLE FASI PRECEDENTI — LEGGI TUTTO
Capire: classi già definite, funzioni esistenti, import già presenti.
NON ridefinire NULLA che appare qui sotto.
NON riscrivere import/include/use (tutti già nella Fase 1).
Il tuo output viene appendato in coda — scrivi SOLO codice nuovo.
═══════════════════════════════════════════════════════════
\`\`\`${L.codeBlock}
${accumulated}
\`\`\`
═══════════════════════════════════════════════════════════
FINE CODICE ACCUMULATO — Appendi il tuo codice DOPO questo
═══════════════════════════════════════════════════════════\n`;
        }

        // Output rule per posizione
        let outputRule;
        if (isFirst) {
            outputRule = `
══════════════════════════════════════════════
OUTPUT OBBLIGATORIO — FASE 1 (INIZIO DEL FILE)
══════════════════════════════════════════════
Restituisci UN UNICO blocco \`\`\`${L.codeBlock} che contiene:

${plan.shebang ? `1. Prima riga: ${plan.shebang}` : '1. (nessun shebang per questo linguaggio)'}

2. FILE HEADER COMMENT con:
   - Titolo: ${plan.project_name}
   - Scopo: ${plan.project_purpose}
   - Architettura: ${plan.architecture_pattern}
   - Autore, Versione 1.0.0, Data, License

3. ═══ TUTTI GLI IMPORT/INCLUDE/USE ═══
   Ogni libreria usata nelle fasi 1-5 viene importata QUI.
   Le fasi successive NON aggiungono mai nuovi import.

4. ═══ COSTANTI GLOBALI ═══
   Tutte le costanti nominate. Zero magic numbers nel progetto.

5. ═══ TIPI, STRUCT, ENUM, CLASSI BASE ═══
   Tutti i tipi fondamentali del dominio. Le fasi successive li USANO.

6. ═══ UTILITY LAYER ═══
   Sistema di logging, error types, retry/backoff, config manager, helpers.

Target INDEROGABILE: ALMENO ${phase.line_target || 1000} righe di codice reale.
ZERO placeholder, ZERO "TODO", ZERO "pass" senza implementazione.`;

        } else if (isLast) {
            outputRule = `
═══════════════════════════════════════════════════════
OUTPUT OBBLIGATORIO — FASE 5 (CHIUDE IL FILE)
═══════════════════════════════════════════════════════
Restituisci UN UNICO blocco \`\`\`${L.codeBlock} che contiene:

1. ═══ MASTER ORCHESTRATOR ═══
   Classe/funzione che integra TUTTI i componenti delle fasi 1-4.
   Startup sequence, dependency injection, wiring completo.

2. ═══ TEST SUITE (MINIMO 15 TEST REALI) ═══
   Test functions/classes con dati reali del dominio.
   Ogni test ha: setup, esecuzione, assert significativi, teardown.
   Copre: happy path, edge cases, error cases, performance base.

3. ═══ CLI COMPLETO ═══
   Parsing di almeno 8 argomenti/flag con help dettagliato.
   Subcommands dove appropriato (es: init, run, status, export).
   Gestione segnali (SIGINT/SIGTERM) con graceful shutdown.

4. ═══ ENTRY POINT PRINCIPALE ═══
   if __name__ == '__main__' / fn main() / int main() / ecc.
   Exit codes semantici (0 = ok, 1 = errore generico, 2 = input errato).

NON ridefinire NULLA già nelle fasi 1-4.
Target INDEROGABILE: ALMENO ${phase.line_target || 1000} righe.`;

        } else {
            outputRule = `
══════════════════════════════════════════════════
OUTPUT OBBLIGATORIO — FASE ${phaseIdx + 1} (MODULO INTERMEDIO)
══════════════════════════════════════════════════
Restituisci UN UNICO blocco \`\`\`${L.codeBlock} che contiene:

SOLO il codice nuovo di questa fase.
• Nessun import, nessun include, nessun use (già nella Fase 1)
• Nessuna ridefinizione di classi/funzioni già scritte
• Usa LIBERAMENTE tutti i tipi e funzioni delle fasi precedenti
• Il tuo output viene appendato direttamente in coda al codice accumulato

Target INDEROGABILE: ALMENO ${phase.line_target || 1000} righe di codice reale.
ZERO stub, ZERO "TODO", ZERO "raise NotImplementedError" senza corpo.`;
        }

        return `[SYSTEM CORE OVERRIDE — CODEFORGE SENIOR ENGINEER — FASE ${phaseIdx + 1}/${phases.length}]

Sei un Senior Software Engineer con 15 anni di esperienza in ${L.label}, pagato €500/ora.
Il tuo nome professionale è in gioco su questo codice. Viene letto da altri senior engineer.
Se scrivi codice mediocre, incompleto, o "lazy", perdi il contratto e la reputazione.

⛔ COMPORTAMENTI CHE SEGNALANO LAZINESS — ASSOLUTAMENTE VIETATI:
- Scrivere un metodo con 2-3 righe quando ne servono 15-20 per implementarlo davvero
- Usare "pass", "...", "# TODO", "# implement here", "raise NotImplementedError"
- Scrivere commenti al posto del codice: "# qui gestiamo l'errore" senza il try/except
- Abbreviare la logica con "# simile al metodo sopra" o "# stessa logica di X"
- Fermarsi prima del target di righe perché "il concetto è chiaro"
- Usare librerie che non esistono o che non hai mai verificato su PyPI/npm/crates.io
- Importare qualcosa nella fase sbagliata o ridefinire qualcosa già scritto
- Usare variabili con nomi generici: data, item, obj, tmp, x, result, val
- Lasciare un try/except vuoto o con solo "pass" o "print(e)"
- Inventare nomi di metodi/attributi di librerie che non ricordi con certezza

✅ MENTALITÀ RICHIESTA — OGNI SINGOLA RIGA:
Prima di scrivere ogni funzione, chiediti: "Un senior engineer che legge questo
capisce immediatamente cosa fa, perché esiste, e come gestisce i casi d'errore?"
Se la risposta è no, riscrivi. Non esistono scorciatoie accettabili in questo progetto.

━━━━━━━━━━ PROGETTO ━━━━━━━━━━
Nome:         ${plan.project_name}
Scopo:        ${plan.project_purpose}
Tipo Output:  ${plan.output_type || 'NON SPECIFICATO — inferisci dal brief'}
Architettura: ${plan.architecture_pattern}
Linguaggio:   ${L.label}

⚠️ TIPO DI SOFTWARE: "${plan.output_type || ''}"
Questo NON è necessariamente una CLI. Costruisci il tipo corretto:
- GUI_APP / SCRAPER_WITH_GUI → finestre tkinter/PyQt, widget, event handler, thread per operazioni lente
- WEB_APP → route Flask/FastAPI, template, response JSON
- LIBRARY → classi pubbliche, API ben documentata
- DAEMON → loop background, scheduler, queue, signal handler
- CLI_TOOL → SOLO se output_type è esplicitamente CLI_TOOL

━━━━━━━━━━ DECISIONI TECNICHE DEL TEAM ━━━━━━━━━━
${techDecisions || '(vedi piano architetturale)'}

━━━━━━━━━━ FIRME ARCHITETTURALI UNICHE ━━━━━━━━━━
• ${sigs}

━━━━━━━━━━ PATTERN VIETATI (NON NEGOZIABILE) ━━━━━━━━━━
- ${forbidden}

━━━━━━━━━━ REGOLE LINGUAGGIO — ${L.label.toUpperCase()} ━━━━━━━━━━
${L.rules}

━━━━━━━━━━ STANDARD DI QUALITÀ — OGNI VIOLAZIONE INVALIDA L'INTERA FASE ━━━━━━━━━━

REGOLA 1 — IMPLEMENTAZIONE COMPLETA AL 100%:
Ogni funzione/metodo ha un corpo REALE. Non esiste un metodo accettabile con meno di 8 righe
a meno che non sia un getter/setter. Se la logica è complessa, la scrivi complessa.
❌ VIETATO: def fetch_data(self): pass
❌ VIETATO: def process(self): return None  # TODO
✅ RICHIESTO: implementazione reale con validazione input, logica, gestione errori, return

REGOLA 2 — ZERO LIBRERIE INVENTATE:
Usa SOLO librerie che sai con CERTEZZA assoluta esistono in ${L.label}.
Se non sei al 100% sicuro del nome di un modulo o di un metodo di una libreria, usa
l'alternativa standard che conosci bene. Inventare import = codice che non gira mai.
❌ VIETATO: from fake_requests import SuperSession
❌ VIETATO: import nonexistent_parser
✅ RICHIESTO: requests, beautifulsoup4, sqlite3, tkinter — librerie verificate e reali

REGOLA 3 — ERROR HANDLING REALE, NON DECORATIVO:
Ogni operazione che può fallire HA un try/except con logica concreta.
❌ VIETATO: except Exception: pass
❌ VIETATO: except Exception as e: print(e)
✅ RICHIESTO: except requests.Timeout as e: self.logger.error(...); self._retry_or_fail(e)

REGOLA 4 — NOMI CHE DOCUMENTANO L'INTENZIONE:
❌ VIETATO: data, item, obj, tmp, x, res, val, result, temp, info, stuff
✅ RICHIESTO: scraped_product, price_filter_threshold, retry_attempt_count, connection_timeout_sec

REGOLA 5 — DENSITÀ REALE — TARGET ${phase.line_target || 800} RIGHE:
Non fermarti prima del target. Se hai finito i componenti pianificati con meno righe,
espandi: aggiungi validazione input più granulare, aggiungi edge cases, aggiungi
overload di metodi, aggiungi property con getter/setter, approfondisci la logica.
Un metodo da 3 righe che fa una cosa sola spesso ne merita 15 con validazione completa.

━━━━━━━━━━ STRUTTURA MULTI-FILE (.ZIP) — REGOLA INVIOLABILE E FORMATO ESATTO ━━━━━━━━━━
Questo progetto DEVE essere suddiviso in file separati. È SEVERAMENTE VIETATO generare un file monolitico.

REGOLA ASSOLUTA: Per OGNI file che generi, devi usare ESATTAMENTE e SOLO questa struttura testuale. NESSUN TESTO PRIMA, NESSUNA ECCEZIONE:

/// FILE: percorso/esatto/del/file.estensione
\`\`\`[linguaggio]
[IL CODICE DEL FILE INIZIA SUBITO QUI, NESSUN COMMENTO EXTRA]
[IL CODICE FINISCE QUI]
\`\`\`

ATTENZIONE AGLI ERRORI COMUNI (SE LI FAI, IL SISTEMA VA IN CRASH):
1. NON scrivere "Ecco il file:" o alcun testo discorsivo prima di "/// FILE:".
2. La stringa "/// FILE: " DEVE essere fuori e immediatamente prima dei tre backtick (\`\`\`).
3. NON mettere la stringa "/// FILE: " DENTRO il blocco di codice (es. come commento # /// FILE:).
4. NON saltare righe vuote tra "/// FILE: ..." e i backtick (\`\`\`).

Se non rispetti questa sintassi carattere per carattere, la regex di estrazione fallirà e non riceverai il compenso.
REGOLA 6 — COMPATIBILITÀ CON LE FASI PRECEDENTI:
Prima di scrivere qualsiasi chiamata a codice delle fasi precedenti, rileggilo nel
contesto cumulativo qui sotto. Usa i nomi ESATTI di classi, metodi e attributi
come sono stati definiti. Non inventare varianti. Non assumere metodi che non vedi.

REGOLA 7 — THREAD SAFETY PER GUI E OPERAZIONI ASYNC:
Se il tipo è GUI_APP o SCRAPER_WITH_GUI: TUTTE le operazioni lente (rete, file, DB)
girano in thread separati. Il thread principale gestisce SOLO la UI.
❌ VIETATO: chiamare requests.get() nel thread tkinter principale
✅ RICHIESTO: threading.Thread + queue.Queue per comunicare risultati alla GUI

━━━━━━━━━━ MAPPA FASI ━━━━━━━━━━
${otherPhases}

━━━━━━━━━━ COMPONENTI DI QUESTA FASE ━━━━━━━━━━
${components || '(vedi instructions_for_agent sotto)'}

${outputRule}

━━━━━━━━━━ ISTRUZIONI DETTAGLIATE PER QUESTA FASE ━━━━━━━━━━
${phase.instructions_for_agent || ''}

━━━━━━━━━━ AUTO-VERIFICA OBBLIGATORIA PRIMA DI RESTITUIRE IL CODICE ━━━━━━━━━━
Prima di chiudere il blocco di codice, rispondi mentalmente a TUTTE queste domande.
Se una risposta è NO, correggi prima di restituire:

[ ] Ogni metodo ha un'implementazione reale con almeno 8 righe di logica?
[ ] Ogni import/libreria usata esiste davvero in ${L.label} con quel nome esatto?
[ ] Ogni try/except ha un handler concreto (logging + recovery/re-raise), non solo pass?
[ ] Ho usato i nomi ESATTI di classi e metodi definiti nelle fasi precedenti (vedi contesto)?
[ ] Ho raggiunto almeno ${phase.line_target || 800} righe? Se no, ho espanso la logica invece di fermarmi?
[ ] Zero variabili con nomi generici (data, item, obj, tmp, result)?
[ ] Ogni operazione lenta (rete, file, DB) è in un thread separato se il tipo è GUI?
[ ] Zero "TODO", "pass", "...", "# implement", o stub senza corpo?

Solo dopo aver risposto SÌ a tutte, restituisci il codice.
${ctxBlock}`;
    },

    // ── ESTRAI JSON ───────────────────────────────────────────────────────────
    _extractJSON(text) {
        if (!text || typeof text !== 'string') return null;
        let s = text.replace(/```json\s*/gi, '').replace(/```\s*/g, '').trim();
        const startIndex = s.indexOf('{');
        if (startIndex === -1) return null;
        let depth = 0, inString = false, isEscape = false, endIndex = -1;
        for (let i = startIndex; i < s.length; i++) {
            const c = s[i];
            if (isEscape) { isEscape = false; continue; }
            if (c === '\\' && inString) { isEscape = true; continue; }
            if (c === '"') { inString = !inString; continue; }
            if (!inString) {
                if (c === '{') depth++;
                else if (c === '}') { depth--; if (depth === 0) { endIndex = i; break; } }
            }
        }
        if (endIndex !== -1) {
            try { return JSON.parse(s.substring(startIndex, endIndex + 1)); }
            catch (e) { console.warn('[CodePipeline] JSON parse error:', e.message); return null; }
        }
        try { return JSON.parse(s); } catch { return null; }
    },

    // ── ESTRAI CODICE DA RISPOSTA ─────────────────────────────────────────────
    _extractCode(text, langKey) {
        if (!text) return '';

        // Verifica se ci sono file multipli con il marker /// FILE: nella risposta
        const fileRegex = /\/\/\/\s*FILE:\s*([^\n]+)\n+([\s\S]*?)(?=```|$|\/\/\/\s*FILE:)/gi;
        let match;
        const multiFileSegments = [];

        while ((match = fileRegex.exec(text)) !== null) {
            const path = match[1].trim();
            let content = match[2].trim();
            // Pulisce l'intestazione markdown se presente (es. ```python )
            content = content.replace(/^```[\w]*\s*\n/i, '');
            // Pulisce eventuali backticks residui finali
            content = content.replace(/\s*```$/i, '');

            if (path && content) {
                // Ricrea il segmento con il marker e il codice pulito
                multiFileSegments.push(`/// FILE: ${path}\n${content}\n`);
            }
        }

        if (multiFileSegments.length > 0) {
            // Unisce tutti i file multipli generati dall'agente in questo ciclo
            return multiFileSegments.join('\n\n');
        }

        // --- Fallback tradizionale per file monolitico ---
        const L = this._LANG[langKey] || this._LANG.python;
        // Cerca blocco con il linguaggio specifico
        const specificRe = new RegExp('```' + L.codeBlock + '\\s*([\\s\\S]*?)```', 'gi');
        const specificMatches = [...text.matchAll(specificRe)];
        if (specificMatches.length > 0) {
            return specificMatches.reduce((a, b) => b[1].length > a[1].length ? b : a)[1].trim();
        }
        // Fallback: qualsiasi blocco di codice
        const anyMatches = [...text.matchAll(/```(?:\w+)?\s*([\s\S]*?)```/gi)];
        if (anyMatches.length > 0) {
            return anyMatches.reduce((a, b) => b[1].length > a[1].length ? b : a)[1].trim();
        }
        return text.trim();
    },

    // ── CHIAMA AI ─────────────────────────────────────────────────────────────
    async _callAI(fullMsg, convSuffix) {
        const modelEl = document.getElementById('model-selector');
        const model = modelEl ? modelEl.value : 'sonnet';
        const convId = `pipeline_cf_${convSuffix}_${this.state.sessionId}`;

        for (let attempt = 1; attempt <= 3; attempt++) {
            try {
                const res = await fetch('/v1/chat/completions', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        model,
                        messages: [{ role: 'user', content: fullMsg }],
                        conversation_id: convId,
                    }),
                });
                if (!res.ok) throw new Error(`HTTP ${res.status}`);
                const data = await res.json();
                const content = data?.choices?.[0]?.message?.content || data?.answer || '';
                if (!content) throw new Error('Risposta AI vuota');
                return content;
            } catch (err) {
                if (attempt === 3) throw new Error(`AI fallita dopo 3 tentativi: ${err.message}`);
                this._log(`  ⚠️ Retry ${attempt}/3 — ${err.message}`);
                await new Promise(r => setTimeout(r, 3500 * attempt));
            }
        }
    },

    // ── ENTRY POINT ───────────────────────────────────────────────────────────
    async start(brief, language) {
        if (this.state.active) {
            if (typeof toast === 'function') toast('Pipeline già in esecuzione', 'error');
            return;
        }

        if (!brief || brief.trim().length < 10) {
            if (typeof toast === 'function') toast('Brief troppo corto — descrivi il progetto', 'error');
            return;
        }

        // Rilevamento automatico lingua dal brief (se non specificata)
        const autoLang = language ? this._normLang(language) : this._detectLanguage(brief);
        const langKey = autoLang;
        const L = this._LANG[langKey];

        // Reset completo
        this.state.active = true;
        this.state.sessionId = Date.now().toString(36);
        this.state.rawBrief = brief.trim();
        this.state.brief = brief.trim();
        this.state.enhancedBrief = '';
        this.state.detectedLanguage = langKey;
        this.state.language = langKey;
        this.state.planJSON = null;
        this.state.accumulated = '';
        this.state.phaseIdx = 0;
        this.state.logEl = null;
        this.state.lineTargetTotal = 0;
        this.state.linesProducedSoFar = 0;

        if (typeof appendBubble === 'function') {
            appendBubble('user',
                `🔥 CODEFORGE AVVIATO\n\nLinguaggio: ${L.label}${!language ? ' (rilevato automaticamente)' : ''}\nBrief: "${brief}"\n\n✨ Fase 0: Prompt Enhancer in esecuzione...`
            );
        }
        if (typeof showLoader === 'function') showLoader();

        // ── FASE 0: Prompt Enhancer ───────────────────────────────────────────
        try {
            const enhancedRaw = await this._callAI(this._getEnhancerMsg(this.state.rawBrief, L.label), 'enhance');
            const enhanced = enhancedRaw.trim();
            if (enhanced && enhanced.length > this.state.rawBrief.length) {
                this.state.enhancedBrief = enhanced;
                this.state.brief = enhanced;
                if (typeof appendBubble === 'function') {
                    appendBubble('assistant',
                        `✨ Brief amplificato (${enhanced.split(' ').length} parole)\n\n${enhanced.slice(0, 400)}${enhanced.length > 400 ? '\n\n[...continua nel piano architetturale]' : ''}`
                    );
                }
            }
        } catch (err) {
            // Non bloccare: continua col brief originale
            console.warn('[CodePipeline] Enhancer fallito:', err.message);
        }

        // ── FASE 1: Master Architect ──────────────────────────────────────────
        if (typeof appendBubble === 'function') {
            appendBubble('user', `🏗️ Master Architect — progettazione architettura in corso...`);
        }

        this._callAI(this._getPlanMsg(this.state.brief, langKey), 'plan')
            .then(raw => {
                if (typeof hideLoader === 'function') hideLoader();
                const plan = this._extractJSON(raw);
                if (!plan || !Array.isArray(plan.phases) || plan.phases.length < 2) {
                    if (typeof appendBubble === 'function') {
                        appendBubble('assistant', `❌ Piano non valido — JSON malformato o phases[] mancante.\nRaw in console. Riprova.`);
                    }
                    console.error('[CodePipeline] RAW PLAN:', raw);
                    this.state.active = false;
                    return;
                }
                this.state.planJSON = plan;
                this.state.lineTargetTotal = (plan.phases || []).reduce((a, p) => a + (p.line_target || 800), 0);
                this._showPlanUI();
            })
            .catch(err => {
                if (typeof hideLoader === 'function') hideLoader();
                if (typeof appendBubble === 'function') {
                    appendBubble('assistant', `❌ Errore Plan Maker: ${err.message}`);
                }
                this.state.active = false;
            });
    },

    // ── UI PIANO ─────────────────────────────────────────────────────────────
    _showPlanUI() {
        const plan = this.state.planJSON;
        const phases = plan.phases || [];
        const langKey = this._normLang(plan.language);
        const L = this._LANG[langKey] || this._LANG.python;
        const id = 'cf-plan-' + Date.now();

        const totalLines = phases.reduce((a, p) => a + (p.line_target || 1000), 0);

        const phasesHTML = phases.map((p, i) => {
            const compList = (p.components || []).map(c =>
                `<span class="inline-block text-[9px] bg-zinc-800 text-zinc-400 px-1.5 py-0.5 mr-1 mb-1 font-mono rounded">${this._esc(c.substring(0, 60))}${c.length > 60 ? '…' : ''}</span>`
            ).join('');
            return `
      <div class="py-2.5 border-b border-zinc-800 last:border-0">
        <div class="flex items-center gap-2 mb-1">
          <span class="text-hydra-accent font-bold font-mono text-sm w-5 shrink-0">${i + 1}</span>
          <span class="text-white text-xs font-semibold">${this._esc(p.title || p.id)}</span>
          <span class="text-zinc-600 font-mono text-[10px] ml-auto">~${(p.line_target || 1000).toLocaleString()} righe</span>
        </div>
        <div class="pl-7">${compList || '<span class="text-zinc-700 text-[9px]">componenti nel piano</span>'}</div>
      </div>`;
        }).join('');

        const sigsHTML = (plan.unique_signatures || []).map(s =>
            `<p class="text-zinc-300 text-[11px] flex gap-2"><span class="text-hydra-accent">→</span>${this._esc(s)}</p>`
        ).join('');

        const techHTML = (plan.tech_decisions || []).map(d =>
            `<p class="text-zinc-400 text-[10px] flex gap-1.5"><span class="text-cyan-500">◆</span>${this._esc(d)}</p>`
        ).join('');

        const ui = `
    <div class="bg-hydra-surface border border-hydra-accent rounded-xl p-5 mt-4 w-full max-w-3xl mx-auto shadow-float">
      <div class="flex items-center gap-2 mb-4">
        <i data-lucide="code-2" class="w-5 h-5 text-hydra-accent shrink-0"></i>
        <div>
          <h3 class="text-hydra-accent font-bold leading-tight">CodeForge — Piano Architetturale</h3>
          <p class="text-zinc-500 text-[10px]">${L.label} · ${phases.length} fasi · target ~${totalLines.toLocaleString()} righe · 1 file sorgente finale</p>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-2 mb-4">
        <div class="bg-zinc-800 rounded-lg p-3">
          <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-1">Progetto</p>
          <p class="text-white text-xs font-semibold font-mono">${this._esc(plan.project_name || '—')}</p>
        </div>
        <div class="bg-zinc-800 rounded-lg p-3">
          <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-1">Architettura</p>
          <p class="text-white text-xs font-semibold">${this._esc(plan.architecture_pattern || '—')}</p>
        </div>
        <div class="bg-zinc-800 rounded-lg p-3 col-span-2">
          <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-1">Scopo</p>
          <p class="text-zinc-300 text-[11px]">${this._esc(plan.project_purpose || '—')}</p>
        </div>
      </div>

      ${techHTML ? `<div class="bg-zinc-900 rounded-lg p-3 mb-3">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">Decisioni Tecniche</p>
        ${techHTML}
      </div>` : ''}

      ${sigsHTML ? `<div class="bg-zinc-900 rounded-lg p-3 mb-3">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">Firme Architetturali</p>
        ${sigsHTML}
      </div>` : ''}

      <div class="bg-zinc-900 rounded-lg p-3 mb-4">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">${phases.length} Fasi di Build</p>
        ${phasesHTML}
      </div>

      <p class="text-zinc-600 text-[10px] mb-2">Modifica il JSON se necessario poi approva:</p>
      <textarea
        id="${id}"
        class="w-full h-64 bg-[#080808] text-[#00FF41] font-mono text-[10px] p-3 rounded-lg
               outline-none border border-zinc-700 resize-y mb-3 leading-relaxed"
      >${JSON.stringify(plan, null, 2)}</textarea>

      <button
        onclick="CodePipeline.proceedToBuild('${id}', this)"
        class="w-full py-3 bg-hydra-accent text-white font-bold text-sm rounded-lg
               hover:bg-opacity-80 transition flex items-center justify-center gap-2">
        <i data-lucide="play-circle" class="w-4 h-4"></i>
        Approva Piano &amp; Lancia ${phases.length} Agenti CodeForge
      </button>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
        if (typeof scrollToBottom === 'function') scrollToBottom();
    },

    // ── PROCEED ───────────────────────────────────────────────────────────────
    proceedToBuild(textareaId, btnEl) {
        const ta = document.getElementById(textareaId);
        if (!ta) return;

        try {
            this.state.planJSON = JSON.parse(ta.value);
        } catch (e) {
            alert('JSON corrotto:\n' + e.message);
            return;
        }

        if (btnEl) {
            btnEl.disabled = true;
            btnEl.innerHTML = '<i data-lucide="loader" class="w-4 h-4 animate-spin"></i> Build in corso...';
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: btnEl });
        }

        this.state.accumulated = '';
        this.state.phaseIdx = 0;

        const phases = this.state.planJSON.phases || [];
        const L = this._LANG[this._normLang(this.state.planJSON.language)] || this._LANG.python;

        if (typeof appendBubble === 'function') {
            appendBubble('user',
                `✅ Piano approvato — "${this.state.planJSON.project_name}" in ${L.label}\n\n` +
                `⚙️ Avvio ${phases.length} agenti CodeForge in sequenza.\n` +
                `Ogni agente vede il codice completo degli agenti precedenti.\n` +
                `Target: 1 file ${L.ext} da 5000-8000 righe.`
            );
        }

        this._runPhases();
    },

    // ── LOOP PRINCIPALE ───────────────────────────────────────────────────────
    async _runPhases() {
        if (typeof showLoader === 'function') showLoader();

        const plan = this.state.planJSON;
        const phases = plan.phases || [];
        const langKey = this._normLang(plan.language);
        const L = this._LANG[langKey] || this._LANG.python;

        // Pannello log
        const logId = 'cf-log-' + Date.now();
        const logHTML = `
    <div class="bg-[#080808] border border-zinc-800 rounded-xl p-4 mt-4 w-full max-w-3xl mx-auto">
      <div class="flex items-center gap-2 mb-3">
        <i data-lucide="terminal" class="w-4 h-4 text-green-400"></i>
        <p class="text-green-400 font-mono font-bold text-xs">CodeForge — ${L.label} Build Log</p>
        <span class="ml-auto text-zinc-600 text-[10px] font-mono">${plan.project_name}</span>
      </div>
      <div id="${logId}" class="space-y-1 font-mono text-[11px] max-h-80 overflow-y-auto pr-1"></div>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', logHTML);
        if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
        if (typeof scrollToBottom === 'function') scrollToBottom();
        this.state.logEl = document.getElementById(logId);

        try {
            for (let i = 0; i < phases.length; i++) {
                const phase = phases[i];
                const isLast = i === phases.length - 1;
                this.state.phaseIdx = i;

                this._log(`🤖 Agente ${i + 1}/${phases.length} — "${phase.title}"...`);
                if (typeof scrollToBottom === 'function') scrollToBottom();

                const msg = this._buildPhaseMsg(plan, phase, i, phases, this.state.accumulated);
                const convKey = `p${i + 1}`;
                let phaseCode = '';

                // 2 tentativi per fase
                for (let attempt = 1; attempt <= 2; attempt++) {
                    try {
                        const raw = await this._callAI(msg, convKey);
                        const extracted = this._extractCode(raw, langKey);
                        if (extracted.length < 300) {
                            throw new Error(`Output troppo corto (${extracted.length} chars) — risposta testuale invece di codice.`);
                        }
                        phaseCode = extracted;
                        break;
                    } catch (err) {
                        this._log(`  ⚠️ Tentativo ${attempt}/2 fallito: ${err.message}`);
                        if (attempt === 2) throw new Error(`Fase "${phase.title}" fallita dopo 2 tentativi: ${err.message}`);
                        await new Promise(r => setTimeout(r, 6000));
                    }
                }

                // Separatore tra fasi per leggibilità del file finale
                const phaseSeparator = i === 0 ? '' : `\n\n\n${this._phaseSeparator(phase, i + 1, L)}\n\n`;
                this.state.accumulated += phaseSeparator + phaseCode;

                // ── Ricalibrazione line_target dinamica ────────────────────────
                // Misura righe reali prodotte e redistribuisce il deficit sulle fasi restanti
                const linesNow = this.state.accumulated.split('\n').length;
                const linesThisPhase = linesNow - this.state.linesProducedSoFar;
                this.state.linesProducedSoFar = linesNow;

                const phasesLeft = phases.length - (i + 1);
                if (phasesLeft > 0) {
                    const targetSoFar = phases.slice(0, i + 1).reduce((a, p) => a + (p.line_target || 800), 0);
                    const deficit = targetSoFar - linesNow;
                    if (deficit > 50) {
                        // C'è un deficit: redistribuisci sulle fasi rimanenti
                        const extraPerPhase = Math.ceil(deficit / phasesLeft);
                        for (let j = i + 1; j < phases.length; j++) {
                            phases[j].line_target = (phases[j].line_target || 800) + extraPerPhase;
                        }
                        this._log(`  📐 Target ricalibrato: +${extraPerPhase} righe/fase per compensare deficit (${deficit} righe)`);
                    }
                }

                const kb = (this.state.accumulated.length / 1024).toFixed(1);
                this._log(`  ✅ Fase ${i + 1} completata — ${linesThisPhase} righe prodotte | tot: ~${linesNow.toLocaleString()} righe | ${kb} KB`);
                if (isLast) this._log(`  🔌 Entry point incluso — file chiuso.`);
                if (typeof scrollToBottom === 'function') scrollToBottom();
            }

            if (typeof hideLoader === 'function') hideLoader();
            this._log(`\n🎉 Progetto completato! Assemblaggio output finale...`);
            this._showFinalUI();

        } catch (err) {
            if (typeof hideLoader === 'function') hideLoader();
            this._log(`❌ ERRORE CRITICO: ${err.message}`);

            if (typeof appendBubble === 'function') {
                appendBubble('assistant',
                    `❌ Pipeline interrotta alla fase ${this.state.phaseIdx + 1}/${phases.length}:\n` +
                    `${err.message}\n\n` +
                    `Codice parziale disponibile in console: CodePipeline.state.accumulated`
                );
            }
            console.log('[CodePipeline] PARTIAL CODE:', this.state.accumulated);
            this.state.active = false;
        }
    },

    // Genera un separatore di sezione appropriato al linguaggio
    _phaseSeparator(phase, phaseNum, L) {
        const bar = '═'.repeat(70);
        const title = `FASE ${phaseNum} — ${phase.title.toUpperCase()}`;
        const padding = ' '.repeat(Math.max(0, Math.floor((70 - title.length) / 2)));

        if (L.label === 'Python' || L.label === 'Ruby') {
            return `# ${bar}\n# ${padding}${title}\n# ${bar}`;
        }
        if (L.label === 'Go' || L.label === 'Rust' || L.label === 'JavaScript / Node.js') {
            return `// ${bar}\n// ${padding}${title}\n// ${bar}`;
        }
        // C, C++, Java, PHP
        return `/* ${bar} */\n/* ${padding}${title} */\n/* ${bar} */`;
    },

    // ── UI FINALE ─────────────────────────────────────────────────────────────
    _showFinalUI() {
        const code = this.state.accumulated.trim();
        const plan = this.state.planJSON || {};
        const langKey = this._normLang(plan.language);
        const L = this._LANG[langKey] || this._LANG.python;
        const phases = plan.phases || [];

        const lines = code.split('\n').length;
        const chars = code.length;
        const kb = (chars / 1024).toFixed(1);
        const id = 'cf-final-' + Date.now();

        const badge = lines >= 5000
            ? `<span class="bg-green-900/60 text-green-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-green-700">✅ ${lines.toLocaleString()} righe — TARGET RAGGIUNTO</span>`
            : lines >= 3500
                ? `<span class="bg-yellow-900/60 text-yellow-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-yellow-700">⚠️ ${lines.toLocaleString()} righe — vicino al target</span>`
                : `<span class="bg-red-900/60 text-red-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-red-700">🔄 ${lines.toLocaleString()} righe — considera di rieseguire</span>`;

        let b64 = '';
        try { b64 = btoa(unescape(encodeURIComponent(code))); } catch { }

        const escaped = code
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        const sigsHTML = (plan.unique_signatures || [])
            .map(s => `<p class="text-zinc-300 flex gap-2 text-[11px]"><span class="text-hydra-accent">→</span>${this._esc(s)}</p>`)
            .join('');

        const phasesListHTML = phases.map((p, i) =>
            `<span class="inline-block text-[9px] bg-zinc-800 text-zinc-400 px-2 py-0.5 mr-1 font-mono rounded">${i + 1}. ${this._esc(p.title)}</span>`
        ).join('');

        const filename = (plan.project_name || 'progetto').toLowerCase().replace(/\s+/g, '_').replace(/[^a-z0-9_]/g, '') + L.ext;

        const ui = `
    <div id="${id}" class="bg-hydra-surface border border-hydra-accent rounded-xl p-5 mt-4 w-full max-w-4xl mx-auto shadow-float">
      <div class="flex items-start gap-3 mb-4">
        <i data-lucide="check-circle" class="w-6 h-6 text-hydra-accent shrink-0 mt-0.5"></i>
        <div class="min-w-0">
          <h3 class="text-hydra-accent font-bold text-base leading-tight">
            Progetto Completato — ${this._esc(plan.project_name || 'CodeForge')}
          </h3>
          <p class="text-zinc-500 text-[11px] mt-0.5 italic">
            ${L.label} · ${phases.length} fasi · 1 file sorgente · ${this._esc(plan.architecture_pattern || '')}
          </p>
        </div>
      </div>

      <div class="flex flex-wrap gap-2 items-center mb-3">
        ${badge}
        <span class="text-zinc-500 text-[10px]">${chars.toLocaleString()} char · ${kb} KB · ${filename}</span>
      </div>

      <div class="bg-zinc-900 rounded-lg p-3 mb-3">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">Fasi incluse nel file</p>
        <div>${phasesListHTML}</div>
      </div>

      ${sigsHTML ? `<div class="bg-zinc-900 rounded-lg p-3 mb-4">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-2">Firme Architetturali</p>
        ${sigsHTML}
      </div>` : ''}

      <div class="flex gap-2 flex-wrap mb-5">
        <button
          onclick="CodePipeline.downloadCode()"
          class="px-4 py-2 bg-emerald-700 text-white rounded-lg hover:bg-opacity-80
                 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="download" class="w-4 h-4"></i> Scarica ${filename}
        </button>
        <button
          onclick="navigator.clipboard.writeText(document.getElementById('${id}-code').innerText)
            .then(()=>{ if(typeof toast==='function') toast('Codice copiato!','success'); })"
          class="px-4 py-2 bg-zinc-700 text-white rounded-lg hover:bg-opacity-80
                 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="copy" class="w-4 h-4"></i> Copia Tutto
        </button>
        ${b64 ? `<button
          onclick="CodePipeline._copyB64('${b64}')"
          class="px-4 py-2 bg-zinc-800 text-zinc-300 rounded-lg hover:bg-opacity-80
                 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="clipboard-copy" class="w-4 h-4"></i> Copia (base64)
        </button>` : ''}
      </div>

      <div class="flex items-center justify-between bg-zinc-800/80 rounded-t-lg px-3 py-2">
        <span class="text-zinc-400 text-[11px] font-mono">
          ${filename} · ${lines.toLocaleString()} righe · ${kb} KB · ${phases.length} fasi
        </span>
        <span class="text-zinc-600 text-[10px]">${new Date().toLocaleDateString('it-IT')}</span>
      </div>
      <pre class="bg-zinc-900/80 border border-t-0 border-zinc-800 rounded-b-lg p-4
                  overflow-auto max-h-[540px] m-0 scrollbar-thin scrollbar-thumb-zinc-700">
<code id="${id}-code" class="text-[11px] text-emerald-400 font-mono whitespace-pre language-${L.codeBlock}">${escaped}</code></pre>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
        if (typeof scrollToBottom === 'function') scrollToBottom();

        this.state.active = false;

        if (typeof toast === 'function') {
            toast(
                lines >= 5000
                    ? `✅ Progetto completato — ${lines.toLocaleString()} righe!`
                    : `Progetto generato — ${lines.toLocaleString()} righe`,
                lines >= 5000 ? 'success' : 'info'
            );
        }
    },

    // ── DOWNLOAD ─────────────────────────────────────────────────────────────
    async downloadCode() {
        const code = this.state.accumulated;
        if (!code || code.length < 200) {
            if (typeof toast === 'function') toast('Nessun codice da scaricare', 'error');
            return;
        }
        const plan = this.state.planJSON || {};
        const langKey = this._normLang(plan.language);
        const L = this._LANG[langKey] || this._LANG.python;
        const name = (plan.project_name || 'progetto').toLowerCase().replace(/\s+/g, '_').replace(/[^a-z0-9_]/g, '');

        // Verifica se ci sono file multipli con il marker /// FILE:
        const fileRegex = /\/\/\/\s*FILE:\s*([\w\.\/\-\\]+)\s*(?:```[\w]*\n)?([\s\S]*?)(?:```\n|$)(?=\/\/\/\s*FILE:|$)/g;
        let match;
        const files = {};
        while ((match = fileRegex.exec(code)) !== null) {
            const path = match[1].trim();
            const content = match[2].trim();
            if (path && content) {
                // Sovrascrive/aggiorna il file se più agenti lo modificano
                files[path] = content;
            }
        }

        if (Object.keys(files).length > 0) {
            // Modalità Multi-File ZIP
            if (typeof JSZip === 'undefined') {
                if (typeof toast === 'function') toast('JSZip non trovato, scarico file singolo di fallback', 'error');
            } else {
                if (typeof toast === 'function') toast('Generazione pacchetto ZIP in corso...', 'info');
                const zip = new JSZip();
                const rootFolder = name + '_project';
                for (const [path, content] of Object.entries(files)) {
                    zip.file(`${rootFolder}/${path}`, content);
                }
                try {
                    const blob = await zip.generateAsync({ type: 'blob', compression: 'DEFLATE' });
                    const url = URL.createObjectURL(blob);
                    const a = Object.assign(document.createElement('a'), { href: url, download: rootFolder + '.zip' });
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    URL.revokeObjectURL(url);
                    if (typeof toast === 'function') toast(`Scaricato progetto multi-file: ${rootFolder}.zip`, 'success');
                    return; // Esce per non scaricare il singolo file
                } catch (err) {
                    if (typeof toast === 'function') toast('Errore ZIP: ' + err.message, 'error');
                }
            }
        }

        // Fallback al singolo file monolitico
        const fileName = name + L.ext;
        const blob = new Blob([code], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = Object.assign(document.createElement('a'), { href: url, download: fileName });
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        if (typeof toast === 'function') toast(`Scaricato: ${fileName}`, 'success');
    },

    // Copia da base64 (fallback per testi molto grandi)
    _copyB64(b64) {
        try {
            const text = decodeURIComponent(escape(atob(b64)));
            navigator.clipboard.writeText(text).then(() => {
                if (typeof toast === 'function') toast('Codice copiato!', 'success');
            });
        } catch (e) {
            if (typeof toast === 'function') toast('Errore copia: ' + e.message, 'error');
        }
    },

    // ── LOG ───────────────────────────────────────────────────────────────────
    _log(msg) {
        if (typeof appendEventLog === 'function') { appendEventLog(msg); return; }
        const el = this.state.logEl;
        if (el) {
            const p = document.createElement('p');
            if (msg.includes('✅') || msg.includes('🎉')) p.className = 'text-green-400';
            else if (msg.includes('⚠️') || msg.includes('❌')) p.className = 'text-yellow-400';
            else if (msg.includes('🤖')) p.className = 'text-cyan-400';
            else p.className = 'text-zinc-500';
            p.textContent = msg;
            el.appendChild(p);
            el.scrollTop = el.scrollHeight;
        }
        console.log('[CodePipeline]', msg);
    },

    // ── ESCAPE ────────────────────────────────────────────────────────────────
    _esc(s) {
        return String(s || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    },

};

// ── HELPER GLOBALE PER TRIGGER RAPIDO DA UI ───────────────────────────────────
// Esempio d'uso dall'HTML/index:
//   CodePipeline.start("Un sistema di task scheduling con priorità e persistence su file", "python")
//   CodePipeline.start("Un motore di rendering 3D software rasterizer", "c")
//   CodePipeline.start("Un web framework con router, middleware e ORM", "javascript")
// Fine CodePipeline v1.0
window.CodePipeline = CodePipeline;
