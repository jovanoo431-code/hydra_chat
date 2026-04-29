// ==========================================================================
//  HYDRA WORDPRESS THEME FORGE v3.0 — FULL PIPELINE
//
//  FLUSSO COMPLETO:
//  [0] Brief Enhancer      → espande il brief grezzo in documento creativo
//  [1] Competitor Research → se citi un sito, lo analizza in tempo reale
//  [2] Visual Director     → crea specifiche visive complete (colori, layout, tipo)
//  [3] Plan Maker          → pianifica i file PHP/CSS del tema
//  [4-N] File Builders     → ogni agente genera 1 file, vede tutti i precedenti
//  [BONUS] WooCommerce     → file aggiuntivi auto-generati se e-commerce
//  [BONUS] Live Preview    → preview CSS+HTML nel browser integrato
// ==========================================================================
'use strict';

const Webpipeline = {

    state: {
        active:         false,
        sessionId:      null,
        brief:          '',
        enhancedBrief:  '',
        researchData:   null,
        visualSpec:     '',
        competitorName: null,
        isWooCommerce:  false,
        planJSON:       null,
        files:          {},
        fileIdx:        0,
        logEl:          null,
    },

    REQUIRED_FILES: [
        'style.css','functions.php','header.php','footer.php',
        'front-page.php','page.php','single.php','index.php',
    ],

    WOOCOMMERCE_FILES: [
        {
            filename: 'woocommerce.php', type: 'php',
            description: 'Template wrapper WooCommerce premium',
            instructions_for_agent: `Genera woocommerce.php per un e-commerce di lusso.
STRUTTURA:
1. <?php get_header(); ?>
2. <main id="woo-main" class="woo-canvas">
3. Breadcrumb personalizzato con schema markup BreadcrumbList JSON-LD
4. <?php woocommerce_content(); ?> dentro container .woo-wrapper
5. <?php get_footer(); ?>

CSS INLINE OBBLIGATORIO (min 120 righe di CSS reale nel <style> o come blocco separato):
- .woocommerce ul.products: grid CSS con gap variabile, auto-fill minmax(260px,1fr)
- .woocommerce ul.products li.product: card con overflow hidden, posizione relative, border-radius var(--radius-lg)
- Immagine prodotto: aspect-ratio 4/5, object-fit cover, scale(1.04) on hover con transition var(--transition-main)
- .woocommerce-message / .woocommerce-error: stile toast personalizzato (non i box di default WooCommerce)
- Star rating: stelle SVG custom via clip-path, colore var(--color-accent)
- Badge .onsale: posizione absolute top-left, background var(--color-primary), font-mono, font-size 11px, letter-spacing 0.08em
- Add to cart button: width 100%, padding 14px, border-radius var(--radius-md), hover: translateY(-2px) + shadow var(--shadow-md)
- .woocommerce-pagination: stile numerico minimal, bordi sottili, hover fill var(--color-primary)
- Responsive 768px: griglia 2 colonne; 480px: 1 colonna. Mai layout rotto su mobile.

ANTI-GENERICITÀ: nessun stile identico al tema Storefront. Badge saldi con testo invece di %.-NUMERO.`,
        },
        {
            filename: 'single-product.php', type: 'php',
            description: 'Scheda prodotto WooCommerce editoriale',
            instructions_for_agent: `Genera single-product.php con un layout editoriale premium ispirato a Net-a-Porter o Ssense.
STRUTTURA HTML OBBLIGATORIA:
1. get_header()
2. <div class="product-canvas"> con 2 colonne asimmetriche: gallery 55% / dati 45%
3. GALLERY (colonna sinistra):
   - woocommerce_show_product_images() wrappato in .product-gallery-wrap
   - Thumbnails verticali a sinistra della gallery principale (flex row)
   - Zoom su hover con CSS transform scale(1.08) su .woocommerce-product-gallery__image
   - Badge posizione absolute: "Nuovo", "Bestseller" se in evidenza WP
4. DATI PRODOTTO (colonna destra, sticky top: 120px):
   - Breadcrumb categoría con woocommerce_breadcrumb()
   - the_title() come H1, font var(--font-display), font-size clamp(1.6rem,3vw,2.4rem)
   - Prezzo: woocommerce_template_single_price(), prezzo barrato stile tipografico (non colore rosso banale)
   - Rating: woocommerce_template_single_rating()
   - Short description con tipografia serif italic
   - Variazioni: woocommerce_variable_add_to_cart() — stile swatch quadrato per colori, pill per taglie
   - Add to cart: button full-width, height 56px, border-radius var(--radius-md), con icona bag SVG inline
   - Micro-info sotto button: icona spedizione + reso + materiali (hardcoded pertinente al settore)
5. TAB sezione sotto il fold:
   - 3 tab: Descrizione / Specifiche / Recensioni
   - Tab switcher JavaScript vanilla: data-tab attribute, aria-selected, focus trap
   - woocommerce_output_product_data_tabs() nascosto, contenuto estratto e reiniettato nei tab custom
6. Related products: woocommerce_output_related_products() con override griglia 4 colonne
7. get_footer()

CSS inline dedicato:
- Layout sticky gallery + dati con position sticky
- Swatch colori: width 28px height 28px border-radius 50%, border 2px solid transparent, .selected: border-color var(--color-primary)
- Tab underline animato: after pseudo-element width 0→100% on active, transition 300ms
- Responsive 768px: colonne stack, gallery prima, dati dopo, sticky disabilitato`,
        },
        {
            filename: 'archive-product.php', type: 'php',
            description: 'Catalogo prodotti con filtri e bento-grid',
            instructions_for_agent: `Genera archive-product.php con catalogo editorial-style, ispirato a Dover Street Market o Matches Fashion.
STRUTTURA:
1. get_header()
2. BANNER CATEGORIA: immagine Pollinations AI fullwidth 100vw altezza 280px, overlay gradient, titolo categoria term_description()
3. TOOLBAR: ordinamento woocommerce_catalog_ordering() + conteggio risultati woocommerce_result_count() in flex row justified
4. LAYOUT PRINCIPALE — 2 colonne: sidebar 24% + catalogo 76%

SIDEBAR (sticky top 100px):
- Titolo "FILTRA" in font-mono uppercase letter-spacing 0.2em
- Widget categorie: wp_list_categories() stilizzato come accordion, chevron SVG rotate on open
- Slider prezzo: input range CSS custom dual-handle (usa 2 input[type=range] sovrapposti), prezzo min/max aggiornato live via JS
- Filtro attributi: checkbox custom con checkmark SVG inline, label font-size 13px
- Button "Azzera filtri": link reset con underline animato
- Su mobile (< 768px): sidebar diventa drawer da sinistra, toggle button fixed bottom-right con icona filter

GRIGLIA PRODOTTI — Bento Layout:
- CSS Grid: grid-template-columns repeat(3, 1fr) + ogni 7 prodotti il primo è span 2 (featured card più grande)
- Card prodotto: immagine aspect-ratio 3/4, overlay hover con "Aggiungi" button che sale dal basso (translateY 100%→0), titolo, prezzo
- Quick view button: apre modal inline (position fixed, backdrop blur, z-index 1000) con dati prodotto via AJAX wc_get_product()
- Lazy load: loading="lazy" su tutte le img, IntersectionObserver per animazione card reveal (fadeInUp staggered con animation-delay incrementale 0.05s per card)

PAGINAZIONE: woocommerce_pagination() custom stile numerica, border-radius pill
get_footer()

JAVASCRIPT inline (vanilla):
- Dual range slider sync
- Filtri AJAX: intercetta submit form, fetch con FormData, aggiorna .products innerHTML senza reload
- Quick view modal: open/close, focus trap, chiudi con ESC
- Stagger reveal cards con IntersectionObserver

Responsive 1024px: sidebar collassa in drawer. 768px: griglia 2 col. 480px: 1 col.`,
        },
    ],

    // ── STEP 0: BRIEF ENHANCER ───────────────────────────────────────────────
    _getEnhancerMsg(roughBrief) {
        return `[SYSTEM — HYDRA BRIEF ENHANCER v3.0]
Sei il Creative Director più premiato al mondo (Pentagram, IDEO, Wieden+Kennedy).
COMPITO: Trasforma il brief grezzo in un CREATIVE BRIEF PROFESSIONALE completo.
REGOLE: Amplifica ciò che è implicito. NON inventare dati falsi. Se il brand non è nominato usa "[Nome Brand]".
OUTPUT: Solo testo del brief. Zero codice. Zero JSON. 700-900 parole. In italiano.

BRIEF GREZZO: "${roughBrief}"

STRUTTURA OBBLIGATORIA:

**IDENTITÀ E POSIZIONAMENTO**
Settore, nicchia, livello mercato (luxury/premium/mid). Cosa rende il brand unico.
Se vago: scegli il posizionamento più ambizioso possibile.

**TARGET — 2 PERSONAS DETTAGLIATE**
Età, professione, reddito, device, abitudini digitali, cosa li convince, cosa li fa scappare.
Specifico: "architetto 38 anni, MacBook Pro, legge Dezeen" batte "adulto moderno".

**OBIETTIVI E KPI (3 misurabili)**
Cosa fa il sito: converte, vende, genera autorità, prenota? KPI numerici precisi.

**IDENTITÀ VISIVA — MOODBOARD IN PAROLE**
Colori con motivazione psicologica (es. "blu notte = fiducia+autorità").
Tipografia: quale emozione (drammatica/tecnica/elegante/ribelle)?
3 riferimenti visivi reali (brand/siti famosi). 2 anti-esempi espliciti.

**ARCHITETTURA DEL CONTENUTO**
Pagine e sezioni con scopo STRATEGICO (non solo il nome).

**TONO E COPY EXAMPLES**
3 headline reali. 3 CTA text. 2 tagline candidate.

**COMPETITOR E DIFFERENZIAZIONE**
2-3 competitor con le loro debolezze. Elemento che renderà questo sito superiore.

**FEATURE WORDPRESS**
Lista tecnica: CPT, form, newsletter, WooCommerce, filtri, slider, ecc.

**VINCOLI TECNICI**
Core Web Vitals, WCAG, SEO, multilingua se necessario.`;
    },

    // ── STEP 1: COMPETITOR DETECTION + RESEARCH ──────────────────────────────
    _detectCompetitor(text) {
        const patterns = [
            /simil[ei]\s+a[d]?\s+([a-zA-Z0-9\-\.]+(?:\.[a-z]{2,4})?)/i,
            /come\s+([a-zA-Z0-9\-\.]+(?:\.[a-z]{2,4})?)/i,
            /layout\s+(?:simile\s+a[d]?\s+|come\s+|di\s+)([a-zA-Z0-9\-\.]+)/i,
            /ispirat[oa]\s+a[d]?\s+([a-zA-Z0-9\-\.]+)/i,
            /stile\s+(?:di\s+)?([a-zA-Z0-9\-\.]+(?:\.(?:com|it|eu|net|org))?)/i,
            /tipo\s+([a-zA-Z0-9\-\.]+(?:\.(?:com|it|eu|net|org))?)/i,
            /(https?:\/\/[a-zA-Z0-9\-\.]+\.[a-z]{2,4})/i,
            /([a-zA-Z0-9\-]+\.(?:com|it|eu|net|org|shop|store))/i,
        ];
        const stopWords = ['wordpress','woocommerce','php','css','html','google','facebook',
            'instagram','youtube','twitter','github','bootstrap','tailwind','jquery'];
        for (const pat of patterns) {
            const m = text.match(pat);
            if (m && m[1]) {
                const name = m[1].trim().toLowerCase().replace(/\.$/, '');
                if (!stopWords.includes(name) && name.length > 2) return name;
            }
        }
        return null;
    },

    _detectWooCommerce(text) {
        const kws = ['ecommerce','e-commerce','e commerce','shop','negozio','store','prodotti',
            'vendita','carrello','cart','checkout','woocommerce','acquisto','catalogo',
            'marketplace','boutique','vetrina online','spedizione','ordini','pagamento',
            'stripe','paypal','scheda prodotto'];
        return kws.some(k => text.toLowerCase().includes(k));
    },

    async _researchCompetitor(nameOrUrl) {
        try {
            this._log(`  🔍 Analisi competitor: "${nameOrUrl}"...`);
            const res = await fetch('/v1/research', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: nameOrUrl }),
            });
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();
            if (!data.error) {
                this._log(`  ✅ Analizzato: ${data.url_fetched}`);
                if (data.nav_items?.length) this._log(`     Nav: ${data.nav_items.slice(0,5).join(' | ')}`);
                if (data.color_hints?.length) this._log(`     Colori: ${data.color_hints.slice(0,5).join(' ')}`);
                if (data.tech_hints?.length)  this._log(`     Tech: ${data.tech_hints.join(', ')}`);
            } else {
                this._log(`  ⚠️ Research parziale: ${data.error}`);
            }
            return data;
        } catch (err) {
            this._log(`  ⚠️ Research fallita — continuo senza dati competitor`);
            return { error: err.message, query: nameOrUrl };
        }
    },

    // ── STEP 2: VISUAL DIRECTOR AGENT ────────────────────────────────────────
    _getVisualDirectorMsg(enhancedBrief, researchData) {
        let competitorBlock = '';
        if (researchData && !researchData.error && researchData.url_fetched) {
            const r = researchData;
            competitorBlock = `
══════════ DATI COMPETITOR (fetchati in tempo reale) ══════════
URL: ${r.url_fetched}
Titolo: ${r.site_title || 'n/d'}
Descrizione: ${r.meta_description || 'n/d'}
Navigazione rilevata: ${(r.nav_items || []).join(' · ') || 'n/d'}
H1: ${(r.h1_headings || []).join(' | ') || 'n/d'}
H2 principali: ${(r.h2_headings || []).slice(0,6).join(' | ') || 'n/d'}
Sezioni trovate (class/id): ${(r.sections_found || []).slice(0,12).join(', ') || 'n/d'}
Colori dominanti: ${(r.color_hints || []).join(' ') || 'n/d'}
Font rilevati: ${(r.font_hints || []).join(', ') || 'n/d'}
Tech stack: ${(r.tech_hints || []).join(', ') || 'n/d'}
Testo estratto: "${(r.raw_text_snippet || '').substring(0,400)}..."
══════════ FINE DATI COMPETITOR ══════════

MISSIONE DIFFERENZIAZIONE: Studia la struttura UX del competitor.
Prendi ciò che funziona (gerarchia nav, struttura info, layout filtri).
Trasformalo in qualcosa visivamente SUPERIORE e completamente diverso esteticamente.
`;
        }

        return `[SYSTEM — HYDRA VISUAL DIRECTOR v3.0]
Sei il Visual Director più rinomato del web (Awwwards SOTD, FWA, CSS Design Awards).
Compito: creare una SPECIFICA VISIVA COMPLETA e AZIONABILE per il tema WordPress.
${competitorBlock}
BRIEF CREATIVO:
${enhancedBrief}

OUTPUT: Documento specifica visiva. Zero codice. Zero JSON. 600-800 parole. Italiano.
NON essere generico. Ogni scelta ha una motivazione strategica.

**IL CONCEPT VISIVO**
Una frase che cattura l'intera estetica. Perché è perfetta per questo brand e target.

**PALETTE — 6 COLORI ESATTI**
Per ognuno: nome var CSS + hex value + motivazione psicologica.
  --color-bg:        #______ — [perché]
  --color-primary:   #______ — [perché]
  --color-secondary: #______ — [perché]
  --color-accent:    #______ — [perché]
  --color-text:      #______ — [perché]
  --color-surface:   #______ — [perché]
Modalità: chiara o scura? Contrasto WCAG AA? Temperatura emotiva?

**TIPOGRAFIA — SISTEMA COMPLETO**
Font display (titoli): nome Google Font esatto + motivazione + weight.
Font body: nome Google Font esatto + line-height consigliato.
Scale tipografica con valori clamp() per H1/H2/H3/body/small.
Letter-spacing, line-height per display.

**LAYOUT E GRIGLIA**
Sistema: 12 colonne? Asimmetrico? Bento-box? Max-width container? Gap standard?
Filosofia spazio: denso (magazzinodata) o arioso (luxury landing)?
Comportamento per breakpoint 480/768/1024/1280px.

**BLUEPRINT HOMEPAGE SEZIONE PER SEZIONE**
Per ogni sezione: layout come wireframe in parole.
  HERO:     [es. "Full viewport, immagine destra 60%, testo sinistra 40%..."]
  FEATURES: [layout specifico]
  ABOUT:    [layout specifico]
  PORTFOLIO:[layout specifico]
  CTA:      [layout specifico]

**COMPONENTI CHIAVE**
Navbar: altezza, blur, trasparenza, mobile: drawer o overlay?
Cards: border-radius, shadow, hover effect, aspect-ratio?
Buttons: 3 varianti (primary/secondary/ghost), border-radius, padding.
Form inputs: stile (outline/underline/filled?), focus state.

**ANIMAZIONI — VALORI ESATTI**
Easing: cubic-bezier(x1, y1, x2, y2) — fornisci i 4 valori.
Durate: hover (ms), reveal-on-scroll (ms), page transition (ms).
Animazione signature unica: un dettaglio che nessun altro ha nel settore.

**3 FIRME VISIVE UNICHE**
Elementi che rendono questo tema riconoscibile istantaneamente nel settore.`;
    },

    _showVisualDirectorUI(visualSpec, researchData) {
        const id    = 'wp-visual-' + Date.now();
        const words = visualSpec.trim().split(/\s+/).filter(Boolean).length;

        let researchCard = '';
        if (researchData && researchData.url_fetched && !researchData.error) {
            const r = researchData;
            const colorSwatches = (r.color_hints || []).slice(0,8).map(c =>
                `<span style="background:${this._esc(c)};width:14px;height:14px;display:inline-block;border-radius:3px;border:1px solid rgba(255,255,255,.15)" title="${this._esc(c)}"></span>`
            ).join('');
            researchCard = `
      <div class="bg-zinc-900 border border-blue-900 rounded-lg p-3 mb-3">
        <p class="text-blue-400 text-[10px] uppercase font-bold mb-2">🔍 Competitor Analizzato — ${this._esc(r.url_fetched)}</p>
        <p class="text-zinc-400 text-[11px] mb-1">${this._esc(r.site_title || 'n/d')}</p>
        <div class="flex items-center gap-2 mb-1">${colorSwatches}<span class="text-zinc-600 text-[10px]">${(r.color_hints||[]).slice(0,4).join(' ')}</span></div>
        <p class="text-zinc-500 text-[10px]">Nav: ${this._esc((r.nav_items||[]).slice(0,6).join(' · '))}</p>
        <p class="text-zinc-600 text-[10px] mt-0.5">Tech: ${this._esc((r.tech_hints||[]).join(', ')||'n/d')}</p>
      </div>`;
        }

        const ui = `
    <div class="bg-hydra-surface border border-emerald-700 rounded-xl p-5 mt-4 w-full max-w-3xl mx-auto shadow-float">
      <div class="flex items-center gap-2 mb-4">
        <i data-lucide="palette" class="w-5 h-5 text-emerald-400 shrink-0"></i>
        <div>
          <h3 class="text-emerald-400 font-bold leading-tight">Step 2 — Visual Director 🎨</h3>
          <p class="text-zinc-500 text-[10px]">Colori esatti, layout, animazioni. Modifica e approva.</p>
        </div>
      </div>
      ${researchCard}
      <div class="mb-1 flex items-center justify-between">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest">Specifica Visiva</p>
        <span class="text-emerald-400 text-[10px] font-mono" id="${id}-wc">${words} parole</span>
      </div>
      <textarea id="${id}-text"
        oninput="(function(el){const w=el.value.trim().split(/\\s+/).filter(Boolean).length;const e=document.getElementById('${id}-wc');if(e)e.textContent=w+' parole';})(this)"
        class="w-full h-80 bg-[#080808] text-zinc-200 text-[11px] p-3 rounded-lg outline-none border border-emerald-800 focus:border-emerald-500 resize-y mb-3 leading-relaxed"
      >${this._esc(visualSpec)}</textarea>
      <button onclick="Webpipeline.proceedWithVisualSpec('${id}-text', this)"
        class="w-full py-3 bg-emerald-700 text-white font-bold text-sm rounded-lg hover:bg-emerald-600 transition flex items-center justify-center gap-2">
        <i data-lucide="layers" class="w-4 h-4"></i>
        Approva Specifica → Lancia Plan Maker
      </button>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
        if (typeof scrollToBottom === 'function') scrollToBottom();
    },

    proceedWithVisualSpec(textareaId, btnEl) {
        const ta = document.getElementById(textareaId);
        if (!ta || !ta.value.trim()) { if (typeof toast==='function') toast('Specifica vuota','error'); return; }
        this.state.visualSpec = ta.value.trim();
        if (btnEl) { btnEl.disabled=true; btnEl.innerHTML='<i data-lucide="loader" class="w-4 h-4 animate-spin"></i> Plan Maker...'; if(typeof lucide!=='undefined') lucide.createIcons({root:btnEl}); }
        if (typeof appendBubble==='function') appendBubble('user', `✅ Specifica Visiva approvata\n\n⚙️ Plan Maker pianifica i file del tema...`);
        if (typeof showLoader==='function') showLoader();

        const fullContext = `${this.state.enhancedBrief}\n\n══ SPECIFICA VISIVA DEL VISUAL DIRECTOR ══\n${this.state.visualSpec}`;
        this._callAI(this._getPlanMsg(fullContext, this.state.isWooCommerce), 'plan')
            .then(raw => {
                if (typeof hideLoader==='function') hideLoader();
                const plan = this._extractJSON(raw);
                if (!plan || !Array.isArray(plan.files) || plan.files.length < 3) {
                    if (typeof appendBubble==='function') appendBubble('assistant','❌ Piano non valido. Output in console.');
                    console.error('[WPForge] RAW PLAN:', raw);
                    this.state.active = false; return;
                }
                // Salva il piano COMPLETO in state (incluse le instructions_for_agent lunghe)
                // La textarea mostrerà solo la struttura leggera, ma state conserva tutto
                this.state.planJSON = plan;
                this._showPlanUI();
            })
            .catch(err => {
                if (typeof hideLoader==='function') hideLoader();
                if (typeof appendBubble==='function') appendBubble('assistant', `❌ Plan Maker: ${err.message}`);
                this.state.active = false;
            });
    },


    // ── ENTRY POINT ──────────────────────────────────────────────────────────
    start(brief) {
        if (this.state.active) { if (typeof toast==='function') toast('Pipeline in esecuzione','error'); return; }
        this.state.isWooCommerce  = this._detectWooCommerce(brief);
        this.state.competitorName = this._detectCompetitor(brief);
        this.state.active         = true;
        this.state.sessionId      = Date.now().toString(36);
        this.state.brief          = brief;
        this.state.enhancedBrief  = '';
        this.state.researchData   = null;
        this.state.visualSpec     = '';
        this.state.planJSON       = null;
        this.state.files          = {};
        this.state.fileIdx        = 0;
        this.state.logEl          = null;

        if (typeof appendBubble==='function') {
            let msg = `🔥 HYDRA WP THEME FORGE v3.0\n\nBrief: "${brief}"\n\n`;
            if (this.state.isWooCommerce)  msg += `🛒 WooCommerce rilevato\n`;
            if (this.state.competitorName) msg += `🔍 Competitor rilevato: "${this.state.competitorName}"\n`;
            msg += `\n✨ Step 0 — Brief Enhancer in esecuzione...`;
            appendBubble('user', msg);
        }
        if (typeof showLoader==='function') showLoader();

        this._callAI(this._getEnhancerMsg(brief), 'enhancer')
            .then(enhanced => {
                if (typeof hideLoader==='function') hideLoader();
                this.state.enhancedBrief = (enhanced && enhanced.trim().length > 100) ? enhanced.trim() : brief;
                this._showEnhancerUI(brief, this.state.enhancedBrief);
            })
            .catch(() => {
                if (typeof hideLoader==='function') hideLoader();
                this.state.enhancedBrief = brief;
                this._showEnhancerUI(brief, brief);
            });
    },

    // ── UI ENHANCER ──────────────────────────────────────────────────────────
    _showEnhancerUI(originalBrief, enhancedBrief) {
        const id    = 'wp-enhancer-' + Date.now();
        const words = enhancedBrief.trim().split(/\s+/).filter(Boolean).length;
        const ui = `
    <div class="bg-hydra-surface border border-purple-700 rounded-xl p-5 mt-4 w-full max-w-3xl mx-auto shadow-float">
      <div class="flex items-center gap-2 mb-4">
        <i data-lucide="wand-2" class="w-5 h-5 text-purple-400 shrink-0"></i>
        <div><h3 class="text-purple-400 font-bold">Step 0 — Brief Enhancer ✨</h3>
        <p class="text-zinc-500 text-[10px]">Brief espanso. Modifica, poi approva per il Visual Director.</p></div>
      </div>
      <div class="bg-zinc-900 rounded-lg p-3 mb-3 border border-zinc-800">
        <p class="text-zinc-500 text-[10px] uppercase mb-1">Brief Originale</p>
        <p class="text-zinc-400 text-xs italic">"${this._esc(originalBrief)}"</p>
      </div>
      <div class="mb-1 flex items-center justify-between">
        <p class="text-zinc-500 text-[10px] uppercase">Brief Potenziato</p>
        <span class="text-purple-400 text-[10px] font-mono" id="${id}-wc">${words} parole</span>
      </div>
      <textarea id="${id}-text"
        oninput="(function(el){const w=el.value.trim().split(/\\s+/).filter(Boolean).length;const e=document.getElementById('${id}-wc');if(e)e.textContent=w+' parole';})(this)"
        class="w-full h-64 bg-[#080808] text-zinc-200 text-[11px] p-3 rounded-lg outline-none border border-purple-800 focus:border-purple-500 resize-y mb-3 leading-relaxed"
      >${this._esc(enhancedBrief)}</textarea>
      <button onclick="Webpipeline.proceedWithEnhancedBrief('${id}-text', this)"
        class="w-full py-3 bg-purple-700 text-white font-bold text-sm rounded-lg hover:bg-purple-600 transition flex items-center justify-center gap-2">
        <i data-lucide="arrow-right" class="w-4 h-4"></i> Approva Brief → Visual Director
      </button>
    </div>`;
        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide !== 'undefined') lucide.createIcons({ root: cont.lastElementChild });
        if (typeof scrollToBottom === 'function') scrollToBottom();
    },

    // ── DOPO ENHANCER → Research + Visual Director ───────────────────────────
    async proceedWithEnhancedBrief(textareaId, btnEl) {
        const ta = document.getElementById(textareaId);
        if (!ta || !ta.value.trim()) { if (typeof toast==='function') toast('Brief vuoto','error'); return; }
        this.state.enhancedBrief = ta.value.trim();
        if (btnEl) { btnEl.disabled=true; btnEl.innerHTML='<i data-lucide="loader" class="w-4 h-4 animate-spin"></i> Analisi...'; if(typeof lucide!=='undefined') lucide.createIcons({root:btnEl}); }
        if (typeof appendBubble==='function') appendBubble('user', `✅ Brief approvato\n\n🔍 Research + 🎨 Visual Director in esecuzione...`);

        const logId = 'vd-log-' + Date.now();
        const logHTML = `<div class="bg-[#080808] border border-zinc-800 rounded-xl p-4 mt-3 w-full max-w-2xl mx-auto">
      <div class="flex items-center gap-2 mb-2"><i data-lucide="terminal" class="w-4 h-4 text-emerald-400"></i>
      <p class="text-emerald-400 font-mono font-bold text-xs">Research + Visual Director</p></div>
      <div id="${logId}" class="space-y-1 font-mono text-[11px] max-h-48 overflow-y-auto pr-1"></div></div>`;
        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', logHTML);
        if (typeof lucide!=='undefined') lucide.createIcons({root: cont.lastElementChild});
        this.state.logEl = document.getElementById(logId);

        let researchData = null;
        const competitor = this.state.competitorName || this._detectCompetitor(this.state.enhancedBrief);
        if (competitor) {
            this.state.competitorName = competitor;
            this._log(`🔍 Competitor: "${competitor}"`);
            if (typeof showLoader==='function') showLoader();
            researchData = await this._researchCompetitor(competitor);
            this.state.researchData = researchData;
            if (typeof hideLoader==='function') hideLoader();
        } else {
            this._log(`ℹ️ Nessun competitor — Visual Director lavora dal brief`);
        }

        this._log(`🎨 Visual Director in esecuzione...`);
        if (typeof showLoader==='function') showLoader();
        try {
            const raw = await this._callAI(this._getVisualDirectorMsg(this.state.enhancedBrief, researchData), 'visual');
            if (typeof hideLoader==='function') hideLoader();
            const visualSpec = (raw && raw.trim().length > 100) ? raw.trim() : 'Specifica non disponibile — modifica manualmente.';
            this.state.visualSpec = visualSpec;
            this._log(`✅ Specifica visiva pronta — ${visualSpec.split(/\s+/).length} parole`);
            this._showVisualDirectorUI(visualSpec, researchData);
        } catch(err) {
            if (typeof hideLoader==='function') hideLoader();
            this._log(`❌ Visual Director: ${err.message}`);
            if (typeof appendBubble==='function') appendBubble('assistant', `❌ Visual Director: ${err.message}`);
            this.state.active = false;
        }
    },

    // ── PLAN MAKER PROMPT ────────────────────────────────────────────────────
    _getPlanMsg(fullContext, isWooCommerce = false) {
        const wooSection = isWooCommerce ? `
FILE WOOCOMMERCE (aggiungi DOPO index.php):
- woocommerce.php       — Template wrapper shop
- single-product.php    — Scheda prodotto
- archive-product.php   — Catalogo con filtri` : '';

        const FILE_INSTRUCTIONS = {
            'style.css': `OBIETTIVO: Costruire un foglio di stile che faccia sembrare il tema realizzato da un'agenzia da €50.000 di budget.
STRUTTURA OBBLIGATORIA (min 600 righe, zero filler):

1. WORDPRESS THEME HEADER — commento speciale nelle prime righe.

2. GOOGLE FONTS @import — font display + body + mono dalla specifica visiva. Un solo @import con tutti i font.

3. :root COMPLETO — ogni singola variabile CSS del tema:
   - Colori: tutti i token dalla specifica (bg, primary, secondary, accent, text, muted, surface, surface-alt, border)
   - Aggiungere: --color-primary-hover (5% più scuro), --color-accent-subtle (primary al 10% opacità)
   - Font: --font-display, --font-body, --font-mono
   - Spacing scale: --space-xs(4px) --space-sm(8px) --space-md(16px) --space-lg(32px) --space-xl(64px) --space-2xl(128px)
   - Container: --container-max(1280px) --container-pad(clamp(16px,5vw,80px))
   - Radius, shadow, transition dalla specifica

4. RESET + BASE:
   *, *::before, *::after { box-sizing: border-box; margin: 0; }
   html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
   body: font-family var(--font-body), color var(--color-text), background var(--color-bg), line-height 1.6
   ::selection: background var(--color-accent), color white
   :focus-visible: outline 2px solid var(--color-accent), outline-offset 3px — mai outline:none senza alternativa

5. TIPOGRAFIA FLUIDA — usa clamp() per ogni heading:
   h1: clamp(2.4rem, 5.5vw, 5rem), font-display, font-weight 700, line-height 1.05, letter-spacing -0.03em
   h2: clamp(1.8rem, 3.5vw, 3.2rem), letter-spacing -0.02em, line-height 1.15
   h3: clamp(1.3rem, 2.5vw, 2rem)
   p: max-width 68ch, line-height 1.75 — mai line-height < 1.5 su corpo testo
   a: color var(--color-primary), text-underline-offset 3px, transition color

6. LAYOUT UTILITIES:
   .container: max-width var(--container-max), margin 0 auto, padding 0 var(--container-pad)
   .section-pad: padding var(--space-2xl) 0
   .grid-2: display grid, grid-template-columns repeat(2,1fr), gap var(--space-lg)
   .grid-3: repeat(3,1fr)
   .grid-4: repeat(4,1fr)
   .flex-center: display flex, align-items center, justify-content center
   .sr-only: screen-reader-only accessibile

7. BUTTONS (3 varianti, ciascuna con :hover :focus :active states):
   .btn: display inline-flex, align-items center, gap 8px, padding 14px 32px, border-radius var(--radius-md), font-weight 600, letter-spacing 0.02em, transition var(--transition-main), cursor pointer, border none
   .btn-primary: bg var(--color-primary), color white, hover: translateY(-2px) + shadow var(--shadow-md)
   .btn-secondary: bg transparent, border 2px solid var(--color-primary), color var(--color-primary), hover: bg var(--color-primary) color white
   .btn-ghost: bg transparent, color var(--color-text), hover: bg var(--color-surface)
   .btn-lg: padding 18px 48px, font-size 1.05rem
   .btn-sm: padding 8px 20px, font-size 0.85rem

8. NAVBAR #site-header:
   position sticky, top 0, z-index 1000, height 72px (desktop) / 60px (mobile)
   background: rgba(var(--color-bg-rgb), 0.85), backdrop-filter blur(16px) saturate(180%)
   border-bottom: 1px solid transparent, transition var(--transition-main)
   .scrolled state: border-bottom-color var(--color-border), shadow var(--shadow-sm)
   .site-header__inner: display flex, align-items center, justify-content space-between, height 100%, container
   Logo: max-height 40px, width auto
   Nav links: font-size 0.9rem, font-weight 500, letter-spacing 0.01em, color var(--color-text), relative
   Nav link hover: color var(--color-primary), after pseudo-element: height 2px, bg var(--color-primary), scaleX(0→1) on hover
   .btn-nav-cta: btn-primary ridotto, height 38px, font-size 0.85rem
   .hamburger: 40px×40px, flex column 3 linee, gap 5px, transizione in X al .open

9. MOBILE MENU:
   position fixed, inset 0, bg var(--color-bg), z-index 999, transform translateX(100%) → translateX(0) al .open
   Animazione: cubic-bezier(0.16,1,0.3,1) 400ms
   Links: font-size clamp(1.8rem,5vw,3rem), font-display, staggered animation-delay

10. HERO SECTION .hero:
    min-height 100vh, display grid, place-items center, position relative, overflow hidden
    Immagine di sfondo: position absolute inset 0, object-fit cover, z-index 0
    Overlay: gradient da rgba(bg,0.7) a rgba(bg,0.2) in diagonale
    .hero__content: position relative z-index 1, text-align dipende dalla specifica visiva
    .hero__title: animazione fadeInUp 0.8s 0.1s both
    .hero__subtitle: animazione fadeInUp 0.8s 0.25s both
    .hero__cta: animazione fadeInUp 0.8s 0.4s both, display flex gap 16px flex-wrap

11. CARDS .card:
    background var(--color-surface), border-radius var(--radius-lg), overflow hidden
    border: 1px solid var(--color-border)
    transition: transform var(--transition-main), shadow var(--transition-main)
    hover: translateY(-6px), shadow var(--shadow-lg)
    .card__image: aspect-ratio 16/9, overflow hidden — img: width 100% height 100% object-fit cover scale(1) → scale(1.05) on card hover
    .card__body: padding var(--space-md)
    .card__title: font-weight 700, line-height 1.2, margin-bottom 8px
    .card__meta: font-size 0.8rem, color var(--color-text-muted), font-mono

12. FORMS:
    .form-group: display flex, flex-direction column, gap 6px
    label: font-size 0.85rem, font-weight 600, letter-spacing 0.02em
    input, textarea, select: width 100%, padding 14px 16px, border: 1.5px solid var(--color-border), border-radius var(--radius-md), background var(--color-surface), color var(--color-text), font-family inherit, transition border-color var(--transition-fast)
    focus: border-color var(--color-primary), outline none, box-shadow 0 0 0 3px var(--color-accent-subtle)
    .form-error: color #ef4444, font-size 0.8rem
    .form-success: color #22c55e

13. FOOTER #site-footer:
    background var(--color-surface-alt), border-top 1px solid var(--color-border)
    .footer__grid: CSS Grid, auto-fill colonne 200px+, gap var(--space-lg), padding var(--space-xl) 0
    .footer__bottom: display flex, justify-content space-between, align-items center, padding var(--space-md) 0, border-top 1px solid var(--color-border), font-size 0.8rem
    Social icons: 36px × 36px, border-radius 50%, border 1px solid var(--color-border), hover: bg var(--color-primary) border-color transparent — SVG inline 18px

14. WORDPRESS CLASSES OBBLIGATORIE:
    .wp-caption, .wp-caption-text, .gallery, .gallery-item, .gallery-icon
    .alignleft: float left, margin 0 var(--space-md) var(--space-md) 0
    .alignright: float right, margin 0 0 var(--space-md) var(--space-md)
    .aligncenter: display block, margin auto
    .alignwide: margin 0 calc(-1 * var(--container-pad))
    .alignfull: margin 0 calc(50% - 50vw), width 100vw
    .wp-block-image, .wp-block-quote: stili Gutenberg coerenti col tema
    .screen-reader-text: sr-only accessibile
    .skip-link: position absolute, transform translateY(-100%), focus: translateY(0)

15. ANIMAZIONI @keyframes:
    fadeInUp: from { opacity 0, translateY 30px } to { opacity 1, translateY 0 }
    fadeIn: from { opacity 0 } to { opacity 1 }
    slideInLeft: from { opacity 0, translateX -40px } to { opacity 1, translateX 0 }
    scaleIn: from { opacity 0, scale 0.92 } to { opacity 1, scale 1 }
    shimmer: loading skeleton animation
    .reveal: opacity 0, translateY 24px — .revealed: opacity 1, translateY 0, transition 0.7s cubic-bezier(0.16,1,0.3,1)
    Stagger: .reveal:nth-child(n) { transition-delay: calc(n * 0.1s) }

16. RESPONSIVE (ogni componente si adatta):
    1280px: container max-width, griglia 4→3 colonne
    1024px: navbar hamburger attivo, grid-3→2, hero layout stack
    768px: grid-2→1, hero centrato, footer stack
    480px: font scale ridotta, padding ridotto, button full-width
    Usa sempre min-width (mobile-first). Mai max-width e min-width mescolati senza logica.

17. DARK MODE (opzionale ma premiante):
    [data-theme="dark"] { --color-bg: #0a0a0a; --color-text: #f0f0f0; ... tutti i token invertiti }
    prefers-color-scheme: dark come fallback`,

            'functions.php': `OBIETTIVO: Il file PHP più completo che un developer senior potrebbe scrivere per un tema premium.
Prefisso funzioni: usa il theme_slug con underscore. ZERO funzioni deprecated. ZERO PHP warnings.
STRUTTURA (min 400 righe reali):

1. AFTER_SETUP_THEME (hook priority 10):
   - add_theme_support: 'title-tag', 'post-thumbnails', 'custom-logo' (con larghezze flex), 'html5' (array completo), 'responsive-embeds', 'wp-block-styles', 'align-wide', 'editor-styles', 'custom-background'
   - set_post_thumbnail_size(1200, 800, true)
   - add_image_size('theme-card', 600, 400, true) — aggiungi anche 'theme-hero' 1920×1080 e 'theme-square' 600×600
   - register_nav_menus: 'primary' e 'footer' (e 'mobile' se layout lo richiede)
   - load_theme_textdomain con get_template_directory()

2. WP_ENQUEUE_SCRIPTS:
   - wp_enqueue_style('theme-style', get_stylesheet_uri(), [], '1.0.0')
   - Google Fonts: wp_enqueue_style con URL API Google Fonts che include entrambi i font (display + body) in un solo request. Usa &display=swap.
   - wp_enqueue_script('theme-main', get_template_directory_uri().'/assets/js/main.js', [], '1.0.0', ['strategy'=>'defer', 'in_footer'=>true])
   - wp_localize_script: passare ajaxurl, nonce, theme_url, is_user_logged_in, rest_url
   - Blocca script jQuery se non necessario (molti temi lo caricano inutilmente)

3. WIDGETS_INIT:
   - register_sidebar per ogni widget area del piano (Sidebar, Footer Col 1, Footer Col 2, almeno)
   - Ogni sidebar: id univoco con prefisso slug, before_widget con classi semantiche, before_title con H3

4. CUSTOMIZER — customize_register (sezioni separate, non tutto in default):
   Sezione "Colori Tema":
   - color_primary (WP_Customize_Color_Control), con sanitize_hex_color, transport 'postMessage' per live preview
   - color_accent stesso setup
   Sezione "Tipografia":
   - Selezione font (WP_Customize_Control select) con lista 20 Google Fonts popolari + valore custom
   Sezione "Header":
   - Logo alternativo scuro/chiaro
   - CTA navbar: testo + URL
   - Sticky header: toggle checkbox
   Sezione "Footer":
   - Testo copyright (sanitize_text_field)
   - Social links: Facebook, Instagram, LinkedIn, Twitter/X, YouTube, TikTok — ciascuno campo URL
   - Footer bottom text
   Sezione "Homepage":
   - Hero title, hero subtitle, hero CTA text + URL
   - Mostra/nascondi sezioni con checkbox
   Aggiungere customize_preview_init con wp_enqueue_script per live preview JS

5. HELPER FUNCTIONS:
   theme_get_social_links(): ritorna array di ['platform'=>'','url'=>'','icon'=>'SVG string'] da Customizer — SVG inline non Font Awesome
   theme_breadcrumb(): breadcrumb manuale senza plugin, con schema markup BreadcrumbList JSON-LD, home → categoria → titolo
   theme_estimated_read_time($post_id): conta parole / 200, ritorna "X min read"
   theme_get_post_meta_bar($post_id): ritorna HTML di autore + data + categorie + read time
   theme_truncate($str, $len): troncamento intelligente a parola intera con ellipsis
   theme_get_nav_cta(): ritorna ['text'=>'','url'=>''] dal Customizer

6. FILTRI WORDPRESS:
   excerpt_length: 25 parole
   excerpt_more: link "Leggi →" con permalink
   body_class: aggiungi classe con numero parole post per CSS personalizzati
   the_content: auto-add .table-responsive wrapper intorno alle tabelle
   image_size_names_choose: aggiungi le custom image size al media uploader

7. FORM CONTATTI AJAX:
   wp_ajax_theme_contact_form e wp_ajax_nopriv_theme_contact_form:
   - Verifica nonce con check_ajax_referer
   - Sanitize: sanitize_text_field su ogni campo, sanitize_email su email, is_email() check
   - Rate limiting: get_transient con IP hash, set_transient per 60 secondi dopo invio
   - Invia con wp_mail() con headers Reply-To
   - Ritorna wp_send_json_success o wp_send_json_error con messaggio localizzato
   - wp_die() alla fine obbligatorio

8. CUSTOM POST TYPES (se rilevanti dal brief — usa register_post_type con tutte le labels):
   Esempio struttura per Portfolio, Team, Testimonianze, FAQ, etc.
   Aggiungere flush_rewrite_rules solo su activation hook, MAI ad ogni caricamento

9. PERFORMANCE + SICUREZZA:
   remove_action('wp_head', 'wp_generator') — rimuove versione WP
   remove_action('wp_head', 'wlwmanifest_link')
   remove_action('wp_head', 'rsd_link')
   add_filter('the_generator', '__return_empty_string')
   Disable XML-RPC se non WooCommerce: add_filter('xmlrpc_enabled', '__return_false')
   add_filter('script_loader_tag'): aggiungi defer/async agli script non critici basandoti su handle
   Lazy loading nativo: add_filter('wp_lazy_loading_enabled', '__return_true')
   add_filter('wp_resource_hints'): preconnect a fonts.googleapis.com e fonts.gstatic.com
   Remove emoji: remove_action wp_head print_emoji_detection_script, wp_print_styles print_emoji_styles — risparmio ~10KB

10. BLOCK EDITOR (Gutenberg):
    add_editor_style() con get_template_directory_uri().'/editor-style.css'
    add_theme_support('editor-color-palette') con i colori del tema (max 8)
    add_theme_support('editor-font-sizes') con scale tipografica del tema
    add_theme_support('editor-gradient-presets') con gradienti coerenti`,

            'header.php': `OBIETTIVO: Header semantico, accessibile, con navbar che farebbe vincere un award Awwwards.
STRUTTURA HTML COMPLETA (min 120 righe):

1. <!DOCTYPE html>
   <html <?php language_attributes(); ?> data-theme="light">
   <head>
     <meta charset="<?php bloginfo('charset'); ?>">
     <meta name="viewport" content="width=device-width, initial-scale=1">
     <meta name="theme-color" content="[colore primario dal piano]">
     <?php wp_head(); ?>
   </head>

2. SKIP LINK (prima cosa nel body, obbligatorio accessibilità WCAG):
   <a class="skip-link" href="#main-content">Vai al contenuto principale</a>

3. <body <?php body_class(); ?>>
   <?php wp_body_open(); ?>

4. <header id="site-header" class="site-header" role="banner">
     <div class="site-header__inner container">

       LOGO BLOCK:
       <div class="site-header__logo">
         <?php if (has_custom_logo()): ?>
           <?php the_custom_logo(); ?>
         <?php else: ?>
           <a href="<?php echo esc_url(home_url('/')); ?>" class="site-logo-text" rel="home">
             <span class="logo-primary"><?php echo esc_html(get_bloginfo('name')); ?></span>
           </a>
         <?php endif; ?>
       </div>

       NAV DESKTOP:
       <nav class="site-nav" id="site-navigation" role="navigation" aria-label="<?php esc_attr_e('Menu principale', 'TEXTDOMAIN'); ?>">
         <?php wp_nav_menu(['theme_location'=>'primary', 'menu_class'=>'nav-list', 'container'=>false, 'fallback_cb'=>false, 'link_before'=>'<span>', 'link_after'=>'</span>']); ?>
       </nav>

       NAV CTA + HAMBURGER:
       <div class="site-header__actions">
         <?php $cta = theme_get_nav_cta(); if ($cta['url']): ?>
         <a href="<?php echo esc_url($cta['url']); ?>" class="btn btn-primary btn-nav-cta"><?php echo esc_html($cta['text']); ?></a>
         <?php endif; ?>
         <button class="hamburger" id="hamburger-btn" aria-expanded="false" aria-controls="mobile-menu" aria-label="<?php esc_attr_e('Apri menu', 'TEXTDOMAIN'); ?>">
           <span class="hamburger__line"></span>
           <span class="hamburger__line"></span>
           <span class="hamburger__line"></span>
         </button>
       </div>

     </div><!-- /.site-header__inner -->
   </header><!-- /#site-header -->

5. MOBILE MENU (fuori dall'header, come fratello):
   <div class="mobile-menu" id="mobile-menu" role="dialog" aria-modal="true" aria-label="Menu mobile" hidden>
     <div class="mobile-menu__inner">
       <button class="mobile-menu__close" aria-label="Chiudi menu"><!-- SVG X --></button>
       <?php wp_nav_menu(['theme_location'=>'primary', 'menu_class'=>'mobile-nav-list', 'container'=>false]); ?>
       <?php if ($cta['url']): ?>
       <a href="<?php echo esc_url($cta['url']); ?>" class="btn btn-primary mobile-cta"><?php echo esc_html($cta['text']); ?></a>
       <?php endif; ?>
       <div class="mobile-menu__social">
         <?php foreach (theme_get_social_links() as $s): ?>
           <a href="<?php echo esc_url($s['url']); ?>" target="_blank" rel="noopener noreferrer" aria-label="<?php echo esc_attr($s['platform']); ?>"><?php echo $s['icon']; ?></a>
         <?php endforeach; ?>
       </div>
     </div>
   </div>
   <div class="mobile-menu__overlay" id="mobile-overlay" aria-hidden="true"></div>

6. <main id="main-content" tabindex="-1">

7. JAVASCRIPT INLINE (tag <script> prima del </body> o in wp_footer, ma per il header includi quello critico):
   Hamburger: toggle aria-expanded, classList .open su hamburger + mobile-menu + body (no scroll), hidden attribute su menu
   Scroll: IntersectionObserver o window.addEventListener scroll → aggiungi .scrolled a #site-header dopo 80px
   Focus trap nel mobile menu: intercetta Tab e Shift+Tab, mantieni focus tra primo e ultimo elemento focusabile
   Chiudi menu con ESC
   Chiudi menu al click sull'overlay
   IntersectionObserver su .reveal: quando entra nel viewport aggiungi .revealed
   Chiudi menu al click su link (SPA-like UX)
   Aggiorna aria-expanded correttamente su ogni stato`,

            'footer.php': `OBIETTIVO: Footer editoriale con struttura a colonne, social links e back-to-top che sembri da agenzia top.
STRUTTURA HTML COMPLETA (min 100 righe):

1. </main><!-- /#main-content -->

2. <footer id="site-footer" class="site-footer" role="contentinfo">

   FOOTER TOP (widget areas):
   <div class="footer__top">
     <div class="container">
       <div class="footer__grid">

         COLONNA BRAND (prima colonna sempre, non un widget ma hard-coded):
         <div class="footer__brand">
           Logo (the_custom_logo() con fallback blogname)
           <p class="footer__tagline"><?php echo esc_html(get_bloginfo('description')); ?></p>
           Social icons da theme_get_social_links() — SVG inline, 36×36px, hover animato
           Newsletter micro-form (action="#", JS intercetta, no plugin)
         </div>

         COLONNE WIDGET:
         <?php for ($i = 1; $i <= 2; $i++): ?>
         <div class="footer__col">
           <?php if (is_active_sidebar("footer-col-{$i}")): ?>
             <?php dynamic_sidebar("footer-col-{$i}"); ?>
           <?php endif; ?>
         </div>
         <?php endfor; ?>

       </div><!-- /.footer__grid -->
     </div><!-- /.container -->
   </div><!-- /.footer__top -->

   FOOTER BOTTOM:
   <div class="footer__bottom">
     <div class="container">
       <div class="footer__bottom-inner">
         <p class="footer__copy">
           © <?php echo date('Y'); ?> <?php echo esc_html(get_bloginfo('name')); ?>.
           <?php echo esc_html(get_theme_mod('footer_copyright_text', __('Tutti i diritti riservati.', 'TEXTDOMAIN'))); ?>
         </p>
         <nav class="footer__nav" aria-label="Menu footer">
           <?php wp_nav_menu(['theme_location'=>'footer', 'menu_class'=>'footer-nav-list', 'container'=>false, 'depth'=>1, 'fallback_cb'=>false]); ?>
         </nav>
         <p class="footer__credits" style="font-size:0.75rem;opacity:0.4">
           Realizzato con <span aria-hidden="true">♥</span><span class="sr-only">amore</span> · Hydra Theme
         </p>
       </div>
     </div>
   </div><!-- /.footer__bottom -->

3. BACK-TO-TOP BUTTON (dopo il footer, prima di wp_footer):
   <button class="back-to-top" id="back-to-top" aria-label="Torna su" hidden>
     SVG freccia su (12×12px)
   </button>
   JavaScript: mostra dopo scroll 400px, smooth scroll al top, animazione fadeIn/Out

4. <?php wp_footer(); ?>
5. </body>
6. </html>

JAVASCRIPT inline per back-to-top:
window scroll listener → toggle hidden attribute su #back-to-top
click: window.scrollTo({top:0,behavior:'smooth'})`,

            'front-page.php': `OBIETTIVO: Homepage che vince Awwwards. Ogni sezione deve avere un layout specifico dalla specifica visiva del Visual Director.
NESSUNA sezione generica. NESSUN Lorem Ipsum. TUTTO specifico al settore del brief.
Struttura min 350 righe PHP/HTML reale:

<?php get_header(); ?>

SEZIONE 1 — HERO (identità visiva del brand):
<section class="hero" aria-labelledby="hero-title">
  <div class="hero__bg">
    <img src="[image.pollinations.ai](https://image.pollinations.ai/prompt/)[DESCRIZIONE%20FOTO%20SPECIFICA%20AL%20SETTORE%20IN%20INGLESE]?width=1920&height=1080&nologo=true" alt="" role="presentation" loading="eager" fetchpriority="high">
    <div class="hero__overlay"></div>
  </div>
  <div class="hero__content container">
    Layout ESATTO dalla specifica visiva (testo a sinistra/centro/destra, dimensioni, animazioni).
    H1 con <?php echo esc_html(get_theme_mod('hero_title', 'TESTO HEADLINE REALE SPECIFICO')); ?>
    Sottotitolo dal Customizer con fallback testo reale specifico al settore
    2 CTA: primaria e secondaria con testi reali (es. "Prenota una consulenza" non "Clicca qui")
    Freccia scroll-down animata: SVG + keyframe bounce
  </div>
</section>

SEZIONE 2 — SOCIAL PROOF BAR (dopo l'hero, prima delle features):
<section class="social-proof-bar">
  Barra orizzontale con: numero clienti, anni di esperienza, valutazione media, certificazioni.
  Dati realistici per il settore. Layout flex con separatori verticali.
  Animazione counter: ogni numero parte da 0 e sale al valore target (JS data-target IntersectionObserver).
</section>

SEZIONE 3 — SERVIZI / FEATURES (3 colonne):
<section class="services section-pad" aria-labelledby="services-title">
  Label sopra il titolo: testo UPPERCASE font-mono font-size 0.8rem letter-spacing 0.15em color var(--color-accent)
  H2 con titolo sezione reale e specifico al settore
  Grid 3 colonne (desktop) → 2 (tablet) → 1 (mobile)
  Ogni card: icona SVG inline (UNICO, non generico — disegna l'icona pertinente al servizio specifico),
  titolo servizio reale, descrizione 2 righe specifica, link "Scopri →"
  Hover card: translateY -6px, shadow aumenta, icona ruota leggermente o scala
  Reveal staggered: .reveal con animation-delay 0s, 0.1s, 0.2s per le 3 card
</section>

SEZIONE 4 — ABOUT / CHI SIAMO (layout asimmetrico 2 colonne):
<section class="about section-pad" aria-labelledby="about-title">
  Testo 45% / Immagine 55% (o inverso — segui specifica visiva)
  Immagine: Pollinations AI pertinente al settore, aspect-ratio 4/5, border-radius var(--radius-lg), leggera rotazione 1.5deg
  Testo: label + H2 + paragrafo 3 righe reale + lista 3-4 punti di forza con checkmark SVG personalizzato
  Stats row: 3 numeri con counter JS (data-target), label sotto, separatori verticali
  CTA button "Scopri la nostra storia"
</section>

SEZIONE 5 — PORTFOLIO / LAVORI / PRODOTTI (bento grid o masonry):
<section class="portfolio section-pad" aria-labelledby="portfolio-title">
  Filtri categoria: lista button con data-filter, JS vanilla che mostra/nasconde cards con fade
  Griglia: CSS Grid con almeno 1 item span-2 (featured) — layout bento asimmetrico
  Ogni card: immagine Pollinations AI DIVERSA e specifica per ogni item, overlay hover con titolo + categoria + link
  Overlay: sale dal basso translateY(100%→0), backdrop blur leggero, colori coerenti
  Almeno 6 items con titoli e categorie reali per il settore
</section>

SEZIONE 6 — TESTIMONIANZE (se pertinente al settore):
<section class="testimonials section-pad">
  Carousel/slider CSS puro: radio button trick o JS vanilla minimale (50 righe max)
  Ogni testimonial: quote SVG grande in background, testo virgolettato, avatar Pollinations AI 80×80px circolare, nome + ruolo + azienda reali e credibili per il settore
  Nav dots animati, auto-play opzionale con pausa su hover
</section>

SEZIONE 7 — CTA FINALE (conversione):
<section class="cta-final section-pad">
  Background: var(--color-primary) o gradient con pattern SVG sottile
  Titolo impattante H2 — domanda o affermazione che risolve il pain point principale del target
  Sottotitolo 1 riga con benefit concreto
  Form contatto inline (nome + email + messaggio breve + submit) — AJAX tramite handler in functions.php
  Oppure 2 CTA affiancati: primario (prenota/acquista) + secondario (scopri di più)
  Garanzie sotto la CTA: icone piccole con "Risposta in 24h", "Nessun impegno", etc. pertinenti al settore
</section>

<?php get_footer(); ?>

REGOLE ANTI-AI OBBLIGATORIE:
- ZERO "Lorem ipsum" o "Testo di esempio"
- Tutti i testi di fallback devono essere specifici al settore reale del brief
- Le immagini Pollinations AI devono avere descrizioni in inglese dettagliate e diverse tra loro
- Ogni sezione deve avere aria-labelledby con id unico
- Tutti i link interni devono usare esc_url(home_url('/percorso'))
- Il form deve avere: action="", method="post", nonce WordPress, honeypot field anti-spam`,

            'page.php': `OBIETTIVO: Template pagina generica che non sembri un template, sembri una pagina disegnata a mano.
STRUTTURA (min 150 righe):

<?php get_header(); ?>

PAGE HERO:
<div class="page-hero">
  Se ha featured image: fullwidth 480px altezza, overlay gradient, titolo sopra
  Se no featured image: hero minimale con solo titolo + breadcrumb su sfondo var(--color-surface)
  <?php if (has_post_thumbnail()): ?>
    <div class="page-hero__image">
      <?php the_post_thumbnail('theme-hero', ['loading'=>'eager', 'fetchpriority'=>'high']); ?>
      <div class="page-hero__overlay"></div>
    </div>
  <?php endif; ?>
  <div class="page-hero__content container">
    <?php theme_breadcrumb(); ?> — con schema JSON-LD
    <h1 class="page-hero__title"><?php the_title(); ?></h1>
  </div>
</div>

LAYOUT CONTENUTO:
<?php while (have_posts()): the_post(); ?>
<div class="page-content-wrap container">
  <div class="page-layout"> // display: grid, 2 colonne: 8fr 4fr se sidebar attiva, 1fr se no sidebar

    COLONNA PRINCIPALE:
    <article class="page-main" id="post-<?php the_ID(); ?>" <?php post_class('entry'); ?>>
      <div class="entry-content">
        <?php the_content(); ?>
        <?php wp_link_pages(['before'=>'<div class="page-links">','after'=>'</div>']); ?>
      </div>
      <?php if (get_edit_post_link()): ?>
        <footer class="entry-footer">
          <?php edit_post_link(__('Modifica pagina', 'TEXTDOMAIN'), '<span class="edit-link">', '</span>'); ?>
        </footer>
      <?php endif; ?>
    </article>

    SIDEBAR (solo se active):
    <?php if (is_active_sidebar('sidebar-1')): ?>
    <aside class="page-sidebar" aria-label="Sidebar">
      <?php dynamic_sidebar('sidebar-1'); ?>
    </aside>
    <?php endif; ?>

  </div>
</div>
<?php endwhile; ?>

CSS inline o classi già in style.css:
.entry-content: max-width 68ch (per leggibilità ottimale), margin auto se centrato
.entry-content h2: border-left 3px solid var(--color-accent), padding-left 16px, margin-top 2.5rem
.entry-content blockquote: border-left 4px solid var(--color-primary), padding 16px 24px, bg var(--color-surface), border-radius 0 var(--radius-md) var(--radius-md) 0, font-style italic
.entry-content img: border-radius var(--radius-md), max-width 100%
.entry-content a: text-decoration underline, underline-offset 3px, hover: color var(--color-primary)
.entry-content table: width 100%, border-collapse collapse, th bg var(--color-surface-alt)
.page-sidebar: sticky top 100px, align-self start

<?php get_footer(); ?>`,

            'single.php': `OBIETTIVO: Template articolo blog che faccia sentire il lettore in una rivista editoriale premium (Monocle, The Atlantic, Bloomberg Businessweek style).
STRUTTURA (min 200 righe):

<?php get_header(); ?>
<?php while (have_posts()): the_post(); ?>

HERO ARTICOLO:
<div class="single-hero">
  Featured image fullwidth 580px altezza, object-position center (o top per ritratti)
  Overlay gradient dal basso: rgba(bg,0) → rgba(bg,0.9)
  Sopra l'overlay:
  - Categoria/e con link: style badge colorato var(--color-primary)
  - H1 con titolo: clamp(1.8rem,4vw,3.2rem), font-display, font-weight 700, max-width 14 parole
  - Meta bar: avatar autore 32px circolare + nome + data formattata "15 Gennaio 2025" + "|" + theme_estimated_read_time()
  - Se no featured image: hero con bg var(--color-surface), padding generoso, stessa struttura testuale
</div>

LAYOUT ARTICOLO:
<div class="single-layout container">

  COLONNA SHARE (sticky, sinistra, desktop only):
  <aside class="single-share" aria-label="Condividi articolo">
    Sticky a 120px dal top
    Icone share: Twitter/X, LinkedIn, Facebook, Copia link — SVG inline, 40×40px, hover animato
    JS per copia link: navigator.clipboard.writeText(window.location.href) + toast feedback
    Nascosta sotto 1024px
  </aside>

  CONTENUTO PRINCIPALE:
  <article class="single-main" itemscope itemtype="[schema.org](https://schema.org/Article)">
    <meta itemprop="datePublished" content="<?php echo get_the_date('c'); ?>">
    <meta itemprop="author" content="<?php echo esc_attr(get_the_author()); ?>">

    INTRO DROPCAP:
    <div class="entry-content single-content" itemprop="articleBody">
      CSS per .single-content p:first-of-type::first-letter: font-size 4rem, float left, line-height 0.8, margin-right 8px, font-display, color var(--color-primary)
      <?php the_content(); ?>
      <?php wp_link_pages(); ?>
    </div>

    TAG:
    <?php the_tags('<div class="entry-tags"><span>Tag:</span>', ' ', '</div>'); ?>

    AUTORE BOX:
    <div class="author-box" itemscope itemtype="[schema.org](https://schema.org/Person)">
      <?php echo get_avatar(get_the_author_meta('ID'), 80, '', '', ['class'=>'author-box__avatar']); ?>
      <div class="author-box__info">
        <p class="author-box__label">Scritto da</p>
        <h3 class="author-box__name" itemprop="name"><?php the_author_posts_link(); ?></h3>
        <p class="author-box__bio" itemprop="description"><?php echo esc_html(get_the_author_meta('description')); ?></p>
      </div>
    </div>

    NAVIGAZIONE POST:
    <nav class="single-navigation" aria-label="Post precedente e successivo">
      Layout: 2 colonne (prev a sinistra, next a destra)
      <?php
      $prev = get_previous_post(); $next = get_next_post();
      if ($prev): ?><a href="<?php echo esc_url(get_permalink($prev)); ?>" class="nav-post nav-post--prev">
        <span class="nav-post__label">← Articolo precedente</span>
        <span class="nav-post__title"><?php echo esc_html(get_the_title($prev)); ?></span>
        <?php if (has_post_thumbnail($prev)) echo get_the_post_thumbnail($prev, 'thumbnail', ['class'=>'nav-post__thumb']); ?>
      </a><?php endif; ?>
      Stesso per next con →
    </nav>

    ARTICOLI CORRELATI:
    <?php
    $cats   = wp_get_post_categories(get_the_ID());
    $related = new WP_Query(['category__in'=>$cats,'post__not_in'=>[get_the_ID()],'posts_per_page'=>3,'orderby'=>'rand']);
    if ($related->have_posts()): ?>
    <section class="related-posts" aria-labelledby="related-title">
      <h2 id="related-title">Potrebbe interessarti</h2>
      <div class="grid-3 related-grid">
        <?php while ($related->have_posts()): $related->the_post(); ?>
          Card compatta: thumbnail (theme-card), titolo linkato, categoria, read time
        <?php endwhile; wp_reset_postdata(); ?>
      </div>
    </section>
    <?php endif; ?>

    COMMENTI:
    <?php comments_template(); ?>

  </article>

</div><!-- /.single-layout -->

<?php endwhile; get_footer(); ?>

CSS SPECIFICO (se non già in style.css):
.single-layout: display grid, grid-template-columns 60px 1fr (share + content) desktop, 1fr mobile
.single-content: max-width 68ch, margin auto, font-size 1.1rem, line-height 1.85
.author-box: display flex, gap 20px, padding 32px, bg var(--color-surface), border-radius var(--radius-lg), border-left 4px solid var(--color-accent), margin-top 3rem`,

            'index.php': `OBIETTIVO: Fallback template universale che gestisce elegantemente ogni stato WordPress. Non deve sembrare un "ripiego" — deve sembrare intenzionale.
STRUTTURA COMPLETA (min 180 righe):

<?php get_header(); ?>

HERO DINAMICO (cambia in base al contesto):
<div class="archive-hero">
  <div class="container">
    <?php theme_breadcrumb(); ?>
    <div class="archive-hero__content">
      <?php
      if (is_home() && !is_front_page()):
        echo '<p class="section-label">Blog</p>';
        echo '<h1>'.esc_html(get_bloginfo('name')).' — Articoli</h1>';
        echo '<p class="archive-hero__desc">'.esc_html(get_bloginfo('description')).'</p>';
      elseif (is_category()):
        echo '<p class="section-label">Categoria</p>';
        echo '<h1>'.single_cat_title('',false).'</h1>';
        echo '<p class="archive-hero__desc">'.esc_html(category_description()).'</p>';
      elseif (is_tag()):
        echo '<p class="section-label">Tag</p>';
        echo '<h1>Articoli su: '.single_tag_title('',false).'</h1>';
      elseif (is_author()):
        echo get_avatar(get_the_author_meta('ID'),80,'','',['class'=>'archive-author-avatar']);
        echo '<h1>'.get_the_author().'</h1>';
        echo '<p>'.esc_html(get_the_author_meta('description')).'</p>';
      elseif (is_search()):
        echo '<p class="section-label">Ricerca</p>';
        echo '<h1>Risultati per: <em>'.get_search_query().'</em></h1>';
      elseif (is_404()):
        echo '<p class="section-label">404</p>';
        echo '<h1>Pagina non trovata</h1>';
        echo '<p>La pagina che cerchi non esiste o è stata spostata.</p>';
      elseif (is_archive()):
        the_archive_title('<h1>','</h1>');
        the_archive_description('<p class="archive-hero__desc">','</p>');
      endif; ?>
    </div>
  </div>
</div>

LAYOUT PRINCIPALE:
<div class="archive-layout container">
  <div class="archive-main-wrap">

    THE LOOP:
    <?php if (have_posts()): ?>

      BARRA RISULTATI (solo su search e archive):
      <?php if (is_search() || is_archive()): ?>
      <div class="results-bar">
        <p class="results-count">
          <?php printf(_n('%s risultato', '%s risultati', $wp_query->found_posts, 'TEXTDOMAIN'), number_format_i18n($wp_query->found_posts)); ?>
        </p>
        ORDINAMENTO select (se archive):
        <select class="archive-sort" onchange="location=this.value">
          <option value="?orderby=date&order=DESC">Più recenti</option>
          <option value="?orderby=title&order=ASC">A→Z</option>
          <option value="?orderby=comment_count&order=DESC">Più commentati</option>
        </select>
      </div>
      <?php endif; ?>

      GRIGLIA ARTICOLI:
      <div class="posts-grid">
        <?php
        $post_count = 0;
        while (have_posts()): the_post();
        $post_count++;
        $is_featured = ($post_count === 1 && is_home()); // Primo articolo featured (più grande)
        ?>
        <article id="post-<?php the_ID(); ?>" <?php post_class('post-card'.($is_featured?' post-card--featured':'')); ?>>
          <?php if (has_post_thumbnail()): ?>
          <div class="post-card__image">
            <a href="<?php the_permalink(); ?>" tabindex="-1" aria-hidden="true">
              <?php the_post_thumbnail($is_featured ? 'theme-hero' : 'theme-card', ['loading'=>'lazy', 'alt'=>esc_attr(get_the_title())]); ?>
            </a>
            Categoria badge (posizione absolute top-left): wp_get_post_categories link
          </div>
          <?php endif; ?>
          <div class="post-card__body">
            <div class="post-card__meta">
              <time datetime="<?php echo get_the_date('c'); ?>"><?php echo get_the_date(); ?></time>
              <span aria-hidden="true">·</span>
              <span><?php echo theme_estimated_read_time(get_the_ID()); ?> min</span>
            </div>
            <h2 class="post-card__title"><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h2>
            <p class="post-card__excerpt"><?php echo wp_trim_words(get_the_excerpt(), 20); ?></p>
            <a href="<?php the_permalink(); ?>" class="post-card__readmore" aria-label="Leggi <?php echo esc_attr(get_the_title()); ?>">
              Leggi l'articolo <span aria-hidden="true">→</span>
            </a>
          </div>
        </article>
        <?php endwhile; ?>
      </div><!-- /.posts-grid -->

      PAGINAZIONE:
      <nav class="pagination-wrap" aria-label="Paginazione articoli">
        <?php
        the_posts_pagination([
          'mid_size'           => 2,
          'prev_text'          => '← Precedenti',
          'next_text'          => 'Successivi →',
          'before_page_number' => '<span class="sr-only">Pagina </span>',
        ]);
        ?>
      </nav>

    <?php else: // NO POSTS ?>

      STATO VUOTO — non un errore, un momento editoriale:
      <div class="no-results">
        SVG illustrazione pertinente (lente di ricerca per search, archivio per archive, etc.)
        <?php if (is_search()): ?>
          <h2>Nessun risultato per "<?php echo get_search_query(); ?>"</h2>
          <p>Prova con parole chiave diverse o sfoglia le categorie.</p>
          <?php get_search_form(); ?>
        <?php elseif (is_404()): ?>
          <h2>Questa pagina non esiste</h2>
          <p>Potrebbe essere stata spostata o eliminata.</p>
          <a href="<?php echo esc_url(home_url('/')); ?>" class="btn btn-primary">Torna alla Home</a>
          Articoli recenti come suggerimento: WP_Query posts_per_page 4
        <?php else: ?>
          <h2>Nessun articolo disponibile</h2>
          <a href="<?php echo esc_url(home_url('/')); ?>" class="btn btn-primary">Torna alla Home</a>
        <?php endif; ?>
      </div>

    <?php endif; ?>

  </div><!-- /.archive-main-wrap -->

  SIDEBAR (se attiva):
  <?php if (is_active_sidebar('sidebar-1') && !is_404()): ?>
  <aside class="archive-sidebar" aria-label="Sidebar">
    <?php dynamic_sidebar('sidebar-1'); ?>
  </aside>
  <?php endif; ?>

</div><!-- /.archive-layout -->

CSS specifico:
.posts-grid: CSS Grid auto-fill minmax(300px,1fr), gap var(--space-lg)
.post-card--featured: grid-column span 2 (desktop), immagine aspect-ratio 16/6
.post-card__image: aspect-ratio 16/9, overflow hidden — img scale on hover
.post-card: card style già da style.css — reveal class per stagger

<?php get_footer(); ?>`,
        };

        return `[SYSTEM — HYDRA WP ARCHITECT v3.0]
Sei il più premiato Architetto di temi WordPress. Hai il creative brief + la specifica visiva del Visual Director.
REGOLA ASSOLUTA #1: Rispondi SOLO con JSON valido. Zero testo prima o dopo.
REGOLA ASSOLUTA #2: Le stringhe JSON NON possono contenere newline letterali, tab letterali, o virgolette doppie non escaped.
  Nel campo "instructions_for_agent": usa \\n per andare a capo, \\" per virgolette, MAI caratteri di newline reali.
  Scrivi le istruzioni su UNA SOLA RIGA LOGICA con \\n come separatori — il JSON deve essere parseabile con JSON.parse() senza errori.
REGOLA ASSOLUTA #3: Ogni "instructions_for_agent" deve essere una stringa compatta — usa frasi dense, non paragrafi con accapo.
REGOLA ASSOLUTA #4 (CRITICA ANTI-CRASH): NON SCRIVERE ASSOLUTAMENTE CODICE SORGENTE NEL JSON! Il campo 'instructions_for_agent' serve SOLO per dare DIRETTIVE in italiano all'agente che scriverà il codice dopo. Descrivi tutto ciò che serve (struttura, classi, logica) in modo ultra-dettagliato, anche lungo, ma NON scrivere MAI codice reale (niente tag PHP, niente blocchi HTML o CSS) nel JSON, altrimenti farai crashare l'intero sistema.

CONTESTO COMPLETO:
${fullContext}

FILE DA GENERARE IN ORDINE:
1. style.css / 2. functions.php / 3. header.php / 4. footer.php
5. front-page.php / 6. page.php / 7. single.php / 8. index.php
${wooSection}

ISTRUZIONI PER FILE (Usa queste istruzioni per descrivere dettagliatamente cosa fare nel campo instructions_for_agent. NON INCLUDERE MAI CODICE REALE):
${Object.entries(FILE_INSTRUCTIONS).map(([fn, inst]) => `\n--- ${fn} ---\n${inst}`).join('\n')}

CRITICO: Nelle instructions_for_agent del JSON, usa i colori/font/layout ESATTI dalla specifica visiva.
Adatta ogni istruzione al settore e al brief specifico — NON copiare le istruzioni letteralmente, ma usale come base per descrivere dettagliatamente cosa l'agente dovrà programmare.

\`\`\`json
{
  "theme_name": "Nome",
  "theme_slug": "nome-slug",
  "theme_description": "Descrizione",
  "author": "Hydra WebForge",
  "author_uri": "https://hydra-webforge.com",
  "version": "1.0.0",
  "text_domain": "nome-slug",
  "site_purpose": "Scopo",
  "aesthetic_name": "Estetica",
  "aesthetic_rationale": "Motivazione",
  "global_tokens": {
    "color_bg": "#hex", "color_primary": "#hex", "color_secondary": "#hex",
    "color_accent": "#hex", "color_text": "#hex", "color_text_muted": "#hex",
    "color_surface": "#hex", "color_surface_alt": "#hex", "color_border": "rgba(0,0,0,0.1)",
    "font_display": "Google Font", "font_body": "Google Font", "font_mono": "JetBrains Mono",
    "border_radius_sm": "4px", "border_radius_md": "8px", "border_radius_lg": "16px",
    "transition_fast": "150ms cubic-bezier(0.16,1,0.3,1)",
    "transition_main": "300ms cubic-bezier(0.16,1,0.3,1)",
    "shadow_sm": "0 2px 8px rgba(0,0,0,0.08)",
    "shadow_md": "0 8px 32px rgba(0,0,0,0.14)",
    "shadow_lg": "0 24px 64px rgba(0,0,0,0.2)"
  },
  "nav_menu_name": "Menu Principale",
  "widget_areas": ["Sidebar","Footer Col 1","Footer Col 2"],
  "unique_signatures": ["firma 1","firma 2","firma 3"],
  "files": [
    {
      "filename": "style.css", "type": "css",
      "description": "Breve descrizione",
      "instructions_for_agent": "Scrivi qui direttive ultra-dettagliate per l'agente senza limiti di lunghezza, MA ASSOLUTAMENTE ZERO CODICE SORGENTE (no snippet PHP/HTML/CSS)."
    }
  ]
}
\`\`\``;
    },

    // ── FILE BUILDER MESSAGE ─────────────────────────────────────────────────
    _buildFileMsg(plan, file, fileIdx, allFiles, generatedFiles) {
        const t = plan.global_tokens || {};
        const isFirst = fileIdx === 0;
        const isLast  = fileIdx === allFiles.length - 1;
        const slug    = (plan.theme_slug || 'hydra-theme').replace(/-/g, '_');

        // Blocco file esistenti — passati come contesto ma SEPARATI con demarcatori netti
        let ctxBlock = '';
        const done = Object.keys(generatedFiles);
        if (done.length > 0) {
            const allCode = done.map(fn => {
                const lang = fn.endsWith('.css') ? 'css' : 'php';
                return `\n<<<FILE: ${fn}>>>\n${generatedFiles[fn]}\n<<<FINE FILE: ${fn}>>>`;
            }).join('\n');
            ctxBlock = `\n\n════════════════════════════════════════
FILE GIÀ GENERATI — SOLO RIFERIMENTO (non riscrivere)
Usa le stesse classi CSS, variabili, prefisso funzioni ${slug}_.
NON ridichiarare nulla già presente in questi file.
${allCode}
════════════════════════════════════════\n`;
        }

        const fileMap = allFiles.map((f, i) =>
            i < fileIdx ? `  ✅ ${f.filename}` : i === fileIdx ? `  ► ${f.filename}  ◄ GENERA QUESTO` : `  ⏳ ${f.filename}`
        ).join('\n');

        // Header WordPress per style.css — come stringa letterale già formattata
        const wpHeader = file.filename === 'style.css'
            ? `/*\nTheme Name:  ${plan.theme_name}\nTheme URI:   ${plan.author_uri || 'https://hydra-webforge.com'}\nAuthor:      ${plan.author || 'Hydra WebForge'}\nAuthor URI:  ${plan.author_uri || 'https://hydra-webforge.com'}\nDescription: ${plan.theme_description || plan.site_purpose}\nVersion:     ${plan.version || '1.0.0'}\nLicense:     GNU General Public License v2 or later\nLicense URI: http://www.gnu.org/licenses/gpl-2.0.html\nText Domain: ${plan.theme_slug || 'hydra-theme'}\nTags: custom-background, custom-logo, custom-menu, featured-images, threaded-comments, translation-ready\n*/\n`
            : '';

        // Regole di output specifiche per tipo file — in TESTA e in CODA al prompt
        const isCss = file.type === 'css';
        const outputLang = isCss ? 'CSS' : 'PHP';
        const firstLine = isCss
            ? `/* Theme Name: ${plan.theme_name} */ (poi @import, poi :root con TUTTI i token, poi CSS min 500 righe)`
            : `<?php\n// Prefisso TUTTE le funzioni: ${slug}_  — min 300 righe — ZERO funzioni già definite negli altri file`;
        const minLines = isCss ? 500 : 300;

        return `════════════════════════════════════════════════════════════
ISTRUZIONE CRITICA — LEGGI PRIMA DI TUTTO
════════════════════════════════════════════════════════════
La tua risposta DEVE essere ESCLUSIVAMENTE il contenuto del file ${file.filename}.
NON scrivere spiegazioni. NON usare blocchi markdown (no backtick, no \`\`\`${isCss?'css':'php'}\`\`\`).
NON scrivere "Ecco il file:", "Questo file...", nessun testo introduttivo.
NON numerare sezioni. NON aggiungere commenti fuori dal codice.
NON aggiungere testo dopo la chiusura del file.
La prima riga della tua risposta DEVE essere la prima riga del file ${file.filename}.
Scrivi SOLO codice ${outputLang} reale. Minimo ${minLines} righe.
════════════════════════════════════════════════════════════

CONTESTO PROGETTO:
Tema WordPress: "${plan.theme_name}"
Estetica: "${plan.aesthetic_name}"
Scopo sito: "${plan.site_purpose}"
${isFirst ? 'RUOLO: Primo file — definisci TUTTE le variabili CSS :root che tutti gli altri file useranno.' : ''}${isLast ? 'RUOLO: Ultimo file — verifica coerenza con tutti i file precedenti.' : ''}

TOKEN DESIGN (usa ESATTAMENTE questi valori):
  --color-bg: ${t.color_bg}
  --color-primary: ${t.color_primary}
  --color-secondary: ${t.color_secondary || t.color_accent}
  --color-accent: ${t.color_accent}
  --color-text: ${t.color_text}
  --color-text-muted: ${t.color_text_muted || '#888'}
  --color-surface: ${t.color_surface}
  --color-surface-alt: ${t.color_surface_alt || t.color_surface}
  --color-border: ${t.color_border || 'rgba(255,255,255,0.1)'}
  --font-display: "${t.font_display}"
  --font-body: "${t.font_body}"
  --font-mono: "${t.font_mono || 'JetBrains Mono'}"
  --radius-sm: ${t.border_radius_sm || '4px'} | --radius-md: ${t.border_radius_md || '8px'} | --radius-lg: ${t.border_radius_lg || '16px'}
  --transition-fast: ${t.transition_fast || '150ms cubic-bezier(0.16,1,0.3,1)'}
  --transition-main: ${t.transition_main || '300ms cubic-bezier(0.16,1,0.3,1)'}
  --shadow-sm: ${t.shadow_sm || '0 2px 8px rgba(0,0,0,0.08)'}
  --shadow-md: ${t.shadow_md || '0 8px 32px rgba(0,0,0,0.14)'}
  --shadow-lg: ${t.shadow_lg || '0 24px 64px rgba(0,0,0,0.2)'}

FIRME VISIVE OBBLIGATORIE (implementa tutte e 3):
${(plan.unique_signatures||[]).map((s,i)=>`  ${i+1}. ${s}`).join('\n')}

STATO BUILD (ordine generazione):
${fileMap}
${ctxBlock}
════════════════════════════════════════════════════════════
FILE DA GENERARE: ${file.filename}
${file.description}
════════════════════════════════════════════════════════════

SPECIFICHE TECNICHE DETTAGLIATE:
${file.instructions_for_agent}

════════════════════════════════════════════════════════════
REGOLE DI QUALITÀ ASSOLUTE (violarle = output scartato):
  1. ZERO testi placeholder — ogni stringa è specifica al settore "${plan.site_purpose}"
  2. :hover/:focus-visible/:active su ogni elemento interattivo, nessuna eccezione
  3. Fluid typography: clamp() su tutti gli heading, mai px fissi sui font-size titoli
  4. CSS Grid/Flexbox — vietati float e table-layout come sistema di layout principale
  5. Animazioni con cubic-bezier esplicito, stagger con animation-delay incrementale
  6. Responsive mobile-first: min-width 480px, 768px, 1024px, 1280px — TUTTI i breakpoint
  7. HTML semantico: article/section/aside/nav/main — aria-label su ogni landmark
  8. Images via Pollinations: https://image.pollinations.ai/prompt/DESCRIZIONE_INGLESE_DETTAGLIATA?width=1920&height=1080&nologo=true
  9. WordPress security: esc_html() esc_url() esc_attr() wp_kses_post() su ogni output dinamico
  10. Zero effetti gimmick (cursor custom, glitch, overlay lampeggianti) — design premium sobrio

STRUTTURA OUTPUT OBBLIGATORIA:
${wpHeader}${firstLine}

INIZIA ORA — prima riga = prima riga del file ${file.filename}:
════════════════════════════════════════════════════════════`;
    },

    // ── UI PIANO ─────────────────────────────────────────────────────────────
    _showPlanUI() {
        const plan  = this.state.planJSON;
        const files = plan.files || [];
        const t     = plan.global_tokens || {};
        const id    = 'wp-plan-' + Date.now();

        const colorKeys = ['color_bg','color_primary','color_secondary','color_accent','color_text','color_surface'];
        const colorsHTML = colorKeys.filter(k=>t[k]).map(k=>`
        <div class="flex items-center gap-1.5 text-[10px]">
          <span style="width:10px;height:10px;background:${this._esc(t[k])};border:1px solid rgba(255,255,255,.15);display:inline-block;flex-shrink:0;"></span>
          <span class="text-zinc-400">${k.replace('color_','')}</span>
          <span class="text-white font-mono">${this._esc(t[k])}</span>
        </div>`).join('');

        const filesHTML = files.map((f,i)=>`
      <div class="py-2 border-b border-zinc-800 last:border-0">
        <div class="flex items-center gap-2">
          <span class="font-mono text-[10px] w-4 shrink-0 text-hydra-accent">${i+1}</span>
          <span class="text-xs">${f.filename.includes('woo')?'🛒':f.type==='css'?'🎨':'🐘'} <span class="font-mono text-white">${this._esc(f.filename)}</span></span>
          <span class="text-zinc-600 text-[10px] ml-auto">${this._esc(f.type)}</span>
        </div>
        <p class="text-zinc-500 text-[10px] pl-5 mt-0.5">${this._esc(f.description)}</p>
      </div>`).join('');

        const ui = `
    <div class="bg-hydra-surface border border-hydra-accent rounded-xl p-5 mt-4 w-full max-w-3xl mx-auto shadow-float">
      <div class="flex items-center gap-2 mb-4">
        <i data-lucide="package" class="w-5 h-5 text-hydra-accent shrink-0"></i>
        <div><h3 class="text-hydra-accent font-bold">Step 3 — Piano WordPress</h3>
        <p class="text-zinc-500 text-[10px]">${files.length} file${this.state.isWooCommerce?' (WooCommerce incluso)':''}</p></div>
      </div>
      <div class="grid grid-cols-2 gap-2 mb-4">
        <div class="bg-zinc-800 rounded-lg p-3">
          <p class="text-zinc-500 text-[10px] uppercase mb-1">Tema</p>
          <p class="text-white text-xs font-semibold">${this._esc(plan.theme_name||'—')}</p>
          <p class="text-zinc-500 text-[10px] font-mono">${this._esc(plan.theme_slug||'—')}</p>
        </div>
        <div class="bg-zinc-800 rounded-lg p-3">
          <p class="text-zinc-500 text-[10px] uppercase mb-1">Estetica</p>
          <p class="text-white text-xs font-semibold">${this._esc(plan.aesthetic_name||'—')}</p>
        </div>
      </div>
      <div class="bg-zinc-900 rounded-lg p-3 mb-3">
        <p class="text-zinc-500 text-[10px] uppercase mb-2">Palette</p>
        <div class="flex flex-wrap gap-3">${colorsHTML}</div>
      </div>
      <div class="bg-zinc-900 rounded-lg p-3 mb-4">${filesHTML}</div>

      <div class="mb-1">
        <p class="text-zinc-500 text-[10px] uppercase tracking-widest mb-1">Modifica piano (solo struttura — le istruzioni non sono mostrate per non corrompere il JSON)</p>
        <p class="text-yellow-600 text-[10px] mb-2">⚠️ Non incollare JSON esterno con istruzioni lunghe — usa questa textarea solo per cambiare nomi, colori, o aggiungere/rimuovere file.</p>
      </div>
      <textarea id="${id}" class="w-full h-56 bg-[#080808] text-[#00FF41] font-mono text-[10px] p-3 rounded-lg outline-none border border-zinc-700 resize-y mb-3">${JSON.stringify({
          theme_name: plan.theme_name,
          theme_slug: plan.theme_slug,
          theme_description: plan.theme_description,
          aesthetic_name: plan.aesthetic_name,
          global_tokens: plan.global_tokens,
          widget_areas: plan.widget_areas,
          unique_signatures: plan.unique_signatures,
          files: (plan.files||[]).map(f => ({
              filename: f.filename,
              type: f.type,
              description: f.description,
          })),
      }, null, 2)}</textarea>
      <p class="text-zinc-600 text-[10px] mb-3">Per approvare senza modifiche, clicca direttamente il bottone. Le istruzioni complete sono preservate in memoria.</p>
      <button onclick="Webpipeline.proceedToBuild('${id}', this)"
        class="w-full py-3 bg-hydra-accent text-white font-bold text-sm rounded-lg hover:bg-opacity-80 transition flex items-center justify-center gap-2">
        <i data-lucide="zap" class="w-4 h-4"></i> Approva &amp; Lancia ${files.length} Agenti${this.state.isWooCommerce?' + WooCommerce':''}
      </button>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide!=='undefined') lucide.createIcons({root: cont.lastElementChild});
        if (typeof scrollToBottom==='function') scrollToBottom();
    },

    // ── PROCEED TO BUILD ─────────────────────────────────────────────────────
    proceedToBuild(textareaId, btnEl) {
        const ta = document.getElementById(textareaId);
        if (!ta) return;

        let parsed = null;
        const raw = ta.value;

        // Tentativo 1: parse diretto
        try { parsed = JSON.parse(raw); } catch (_) {}

        // Tentativo 2: sanitizza newline/tab letterali dentro le stringhe JSON
        // Il problema più comune: instructions_for_agent ha \n reali non escaped
        if (!parsed) {
            try {
                const sanitized = raw.replace(
                    /"((?:[^"\\]|\\.)*)"/g,
                    (_, content) => '"' + content
                        .replace(/\r\n/g, '\\n')
                        .replace(/\n/g, '\\n')
                        .replace(/\r/g, '\\r')
                        .replace(/\t/g, '\\t') + '"'
                );
                parsed = JSON.parse(sanitized);
            } catch (_) {}
        }

        // Tentativo 3: estrai solo la struttura senza instructions_for_agent
        // Se le istruzioni sono corrotte, usa quelle salvate in state
        if (!parsed) {
            try {
                // Sostituisce il contenuto di ogni instructions_for_agent con placeholder
                const stripped = raw.replace(
                    /"instructions_for_agent"\s*:\s*"((?:[^"\\]|\\.)*)"/gs,
                    '"instructions_for_agent": "PLACEHOLDER"'
                );
                const base = JSON.parse(stripped);
                // Reintegra le instructions originali dallo state (se disponibili)
                const statePlan = this.state.planJSON;
                if (statePlan && Array.isArray(base.files)) {
                    base.files.forEach((f, i) => {
                        const orig = statePlan.files?.[i];
                        if (orig && f.filename === orig.filename) {
                            f.instructions_for_agent = orig.instructions_for_agent;
                        }
                    });
                }
                parsed = base;
            } catch (_) {}
        }

        if (!parsed || !Array.isArray(parsed.files) || parsed.files.length === 0) {
            const errMsg = [
                '❌ JSON non valido — possibili cause:',
                '• Hai modificato il testo delle istruzioni (che contengono virgolette/newline)',
                '• Il piano è stato incollato manualmente invece di generato dalla pipeline',
                '',
                'SOLUZIONE: Non modificare le "instructions_for_agent" nella textarea.',
                'Puoi modificare solo: theme_name, theme_slug, colori in global_tokens,',
                'o aggiungere/rimuovere oggetti dall\'array "files" (senza toccare le istruzioni).',
                '',
                'Se vuoi usare un piano esterno, incollalo PRIMA di cliccare "Approva"',
                'e assicurati che sia JSON valido (usa jsonlint.com per verificare).',
            ].join('\n');
            alert(errMsg);
            return;
        }

        // Merge: la textarea mostra struttura leggera (senza instructions_for_agent)
        // ma lo state conserva le instructions originali complete — le reintegriamo qui
        const statePlan = this.state.planJSON;
        if (statePlan && Array.isArray(parsed.files)) {
            // Aggiorna i metadati del piano dalle modifiche dell'utente
            parsed.theme_name        = parsed.theme_name        || statePlan.theme_name;
            parsed.theme_slug        = parsed.theme_slug        || statePlan.theme_slug;
            parsed.theme_description = parsed.theme_description || statePlan.theme_description;
            parsed.aesthetic_name    = parsed.aesthetic_name    || statePlan.aesthetic_name;
            parsed.aesthetic_rationale = parsed.aesthetic_rationale || statePlan.aesthetic_rationale;
            parsed.global_tokens     = parsed.global_tokens     || statePlan.global_tokens;
            parsed.unique_signatures = parsed.unique_signatures || statePlan.unique_signatures;
            parsed.nav_menu_name     = parsed.nav_menu_name     || statePlan.nav_menu_name;
            parsed.widget_areas      = parsed.widget_areas      || statePlan.widget_areas;
            parsed.author            = parsed.author            || statePlan.author;
            parsed.author_uri        = parsed.author_uri        || statePlan.author_uri;
            parsed.version           = parsed.version           || statePlan.version;
            parsed.text_domain       = parsed.text_domain       || statePlan.text_domain;
            parsed.site_purpose      = parsed.site_purpose      || statePlan.site_purpose;

            // Per ogni file nella lista editata, reintegra instructions_for_agent dallo state
            parsed.files.forEach(f => {
                if (!f.instructions_for_agent) {
                    const stateFile = (statePlan.files || []).find(sf => sf.filename === f.filename);
                    if (stateFile) {
                        f.instructions_for_agent = stateFile.instructions_for_agent;
                        f.type                   = f.type || stateFile.type;
                        f.description            = f.description || stateFile.description;
                    } else {
                        // File nuovo aggiunto dall'utente: usa istruzioni generiche
                        f.instructions_for_agent = `Genera ${f.filename} per il tema WordPress "${parsed.theme_name}". Stile: ${parsed.aesthetic_name}. Segui i design token globali.`;
                        f.type = f.type || (f.filename.endsWith('.css') ? 'css' : 'php');
                    }
                }
            });
        }

        if (this.state.isWooCommerce) {
            const existing = (parsed.files || []).map(f => f.filename);
            for (const wf of this.WOOCOMMERCE_FILES) {
                if (!existing.includes(wf.filename)) parsed.files.push(wf);
            }
        }

        this.state.planJSON = parsed;
        if (btnEl) {
            btnEl.disabled = true;
            btnEl.innerHTML = '<i data-lucide="loader" class="w-4 h-4 animate-spin"></i> Build in corso...';
            if (typeof lucide !== 'undefined') lucide.createIcons({ root: btnEl });
        }
        this.state.files = {};
        this.state.fileIdx = 0;
        const plan = this.state.planJSON;
        if (typeof appendBubble === 'function') {
            appendBubble('user', `✅ Piano approvato — "${plan.theme_name}"\n\n⚙️ ${(plan.files || []).length} agenti builder in sequenza...`);
        }
        this._runFiles();
    },

    // ── LOOP FILE BUILDERS ───────────────────────────────────────────────────
    async _runFiles() {
        if (typeof showLoader==='function') showLoader();
        const plan  = this.state.planJSON;
        const files = plan.files || [];

        const logId = 'wp-log-'+Date.now();
        const cont  = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', `
    <div class="bg-[#080808] border border-zinc-800 rounded-xl p-4 mt-4 w-full max-w-3xl mx-auto">
      <div class="flex items-center gap-2 mb-3"><i data-lucide="terminal" class="w-4 h-4 text-green-400"></i>
      <p class="text-green-400 font-mono font-bold text-xs">Hydra WP Forge v3.0 — Build Log</p></div>
      <div id="${logId}" class="space-y-1 font-mono text-[11px] max-h-80 overflow-y-auto pr-1"></div>
    </div>`);
        if (typeof lucide!=='undefined') lucide.createIcons({root: cont.lastElementChild});
        if (typeof scrollToBottom==='function') scrollToBottom();
        this.state.logEl = document.getElementById(logId);

        try {
            for (let i = 0; i < files.length; i++) {
                const file = files[i];
                this.state.fileIdx = i;
                const icon = file.filename.includes('woo')?'🛒':file.type==='css'?'🎨':'🐘';
                this._log(`🤖 Agente ${i+1}/${files.length} — ${icon} "${file.filename}"...`);
                if (typeof scrollToBottom==='function') scrollToBottom();

                const msg = this._buildFileMsg(plan, file, i, files, this.state.files);
                let content = '';
                for (let attempt=1; attempt<=2; attempt++) {
                    try {
                        const raw = await this._callAI(msg, `f${i}`);
                        const ext = this._extractFileContent(raw, file.filename);
                        if (ext.length < 200) throw new Error(`Troppo corto (${ext.length} chars)`);
                        if (file.filename.endsWith('.php') && !ext.includes('<?')) throw new Error('PHP tag mancante');
                        if (file.filename==='style.css' && !ext.includes('Theme Name:')) throw new Error('Header WP mancante');
                        content = ext; break;
                    } catch(err) {
                        this._log(`  ⚠️ Tentativo ${attempt}/2: ${err.message}`);
                        if (attempt===2) throw new Error(`"${file.filename}" fallito: ${err.message}`);
                        await new Promise(r=>setTimeout(r, 35000));
                    }
                }
                this.state.files[file.filename] = content;
                this._log(`  ✅ "${file.filename}" — ${content.split('\n').length} righe | ${(content.length/1024).toFixed(1)} KB`);
                if (i===files.length-1) this._log(`\n🎉 Tutti i ${files.length} file completati!`);
                if (typeof scrollToBottom==='function') scrollToBottom();
            }
            if (typeof hideLoader==='function') hideLoader();
            this._showFinalUI();
        } catch(err) {
            if (typeof hideLoader==='function') hideLoader();
            this._log(`❌ ${err.message}`);
            if (typeof appendBubble==='function') appendBubble('assistant', `❌ Pipeline interrotta: ${err.message}`);
            this.state.active = false;
        }
    },

    // ── UI FINALE ────────────────────────────────────────────────────────────
    _showFinalUI() {
        const plan      = this.state.planJSON || {};
        const files     = this.state.files;
        const slug      = plan.theme_slug || 'hydra-theme';
        const totalLines = Object.values(files).reduce((a,c)=>a+c.split('\n').length,0);
        const totalKB    = (Object.values(files).reduce((a,c)=>a+c.length,0)/1024).toFixed(1);
        const fileCount  = Object.keys(files).length;

        const badge = totalLines>=2000
            ? `<span class="bg-green-900/60 text-green-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-green-700">✅ ${totalLines.toLocaleString()} righe</span>`
            : `<span class="bg-yellow-900/60 text-yellow-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-yellow-700">⚠️ ${totalLines.toLocaleString()} righe</span>`;

        const fileTreeHTML = Object.entries(files).map(([fn,content])=>{
            const lines = content.split('\n').length;
            const kb    = (content.length/1024).toFixed(1);
            const icon  = fn.includes('woo')?'🛒':fn.endsWith('.css')?'🎨':'🐘';
            const esc   = content.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').substring(0,2000);
            const pid   = `p-${fn.replace(/\./g,'-')}-${Date.now()}`;
            return `
      <div class="border-b border-zinc-800 last:border-0">
        <button onclick="document.getElementById('${pid}').classList.toggle('hidden')"
          class="w-full flex items-center gap-2 py-2.5 hover:bg-zinc-800/50 px-2 rounded transition">
          <span>${icon}</span><span class="font-mono text-white text-xs">${this._esc(fn)}</span>
          <span class="text-zinc-500 text-[10px] ml-auto">${lines} righe · ${kb} KB</span>
          <i data-lucide="chevron-down" class="w-3 h-3 text-zinc-600"></i>
        </button>
        <div id="${pid}" class="hidden px-2 pb-3">
          <pre class="bg-zinc-900/80 border border-zinc-800 rounded p-3 overflow-auto max-h-48 m-0">
<code class="text-[10px] text-emerald-400 font-mono whitespace-pre">${esc}${content.length>2000?'\n...(troncato)':''}</code></pre>
          <div class="flex gap-2 mt-2">
            <button onclick="Webpipeline._downloadSingleFile('${this._esc(fn)}')" class="px-3 py-1.5 bg-zinc-700 text-white text-[11px] rounded hover:bg-zinc-600 font-mono">⬇ ${this._esc(fn)}</button>
            <button onclick="navigator.clipboard.writeText(Webpipeline.state.files['${this._esc(fn)}']).then(()=>{if(typeof toast==='function')toast('Copiato!','success');})" class="px-3 py-1.5 bg-zinc-700 text-white text-[11px] rounded hover:bg-zinc-600">📋 Copia</button>
          </div>
        </div>
      </div>`;
        }).join('');

        const ui = `
    <div class="bg-hydra-surface border border-hydra-accent rounded-xl p-5 mt-4 w-full max-w-4xl mx-auto shadow-float">
      <div class="flex items-start gap-3 mb-4">
        <i data-lucide="package-check" class="w-6 h-6 text-hydra-accent shrink-0 mt-0.5"></i>
        <div>
          <h3 class="text-hydra-accent font-bold text-base">${this._esc(plan.theme_name||'Tema WordPress')}</h3>
          <p class="text-zinc-500 text-[11px] italic">${this._esc(plan.aesthetic_name||'')} · ${fileCount} file · pronto per WordPress</p>
        </div>
      </div>
      <div class="flex flex-wrap gap-2 items-center mb-4">
        ${badge}
        <span class="text-zinc-500 text-[10px]">${totalKB} KB · ${fileCount} file</span>
        ${this.state.isWooCommerce?'<span class="bg-orange-900/60 text-orange-300 text-[10px] font-bold px-2 py-1 rounded-full border border-orange-700">🛒 WooCommerce</span>':''}
      </div>
      <div class="bg-zinc-900 rounded-lg p-3 mb-4 text-[11px] text-zinc-400">
        <p class="text-zinc-300 font-semibold mb-1">📦 Installazione:</p>
        <p>1. Scarica ZIP → <span class="font-mono text-white">WP Admin → Aspetto → Temi → Carica</span></p>
        <p>2. Oppure estrai in <span class="font-mono text-white">wp-content/themes/${this._esc(slug)}/</span></p>
      </div>
      <div class="bg-zinc-900 rounded-lg mb-4">
        <p class="text-zinc-500 text-[10px] uppercase px-3 pt-3 pb-2">File generati (clicca per anteprima)</p>
        ${fileTreeHTML}
      </div>
      <div class="flex gap-2 flex-wrap">
        <button onclick="Webpipeline.downloadThemeZip()" class="px-4 py-2 bg-hydra-accent text-white rounded-lg hover:bg-opacity-80 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="download" class="w-4 h-4"></i> ${this._esc(slug)}.zip
        </button>
        <button onclick="Webpipeline.previewTheme()" class="px-4 py-2 bg-blue-700 text-white rounded-lg hover:bg-blue-600 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="eye" class="w-4 h-4"></i> Preview Live
        </button>
        <button onclick="Webpipeline._downloadAllSeparate()" class="px-4 py-2 bg-zinc-700 text-white rounded-lg hover:bg-opacity-80 font-bold text-sm flex items-center gap-1.5 transition">
          <i data-lucide="files" class="w-4 h-4"></i> File Singoli
        </button>
      </div>
    </div>`;

        const cont = document.getElementById('chat-container');
        cont.insertAdjacentHTML('beforeend', ui);
        if (typeof lucide!=='undefined') lucide.createIcons({root: cont.lastElementChild});
        if (typeof scrollToBottom==='function') scrollToBottom();
        this.state.active = false;
        if (typeof toast==='function') toast(`✅ "${plan.theme_name}" — ${totalLines.toLocaleString()} righe!`, 'success');
    },

    // ── PREVIEW LIVE ─────────────────────────────────────────────────────────
    async previewTheme() {
        const files     = this.state.files;
        const themeName = this.state.planJSON?.theme_name || 'Hydra Theme';
        if (!files || !Object.keys(files).length) { if(typeof toast==='function') toast('Nessun file','error'); return; }
        if (typeof toast==='function') toast('Generazione preview...','info');
        try {
            const res = await fetch('/v1/wp-preview/start', {
                method:'POST', headers:{'Content-Type':'application/json'},
                body: JSON.stringify({files, theme_name: themeName}),
            });
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();
            if (data.status==='ok') {
                window.open(data.preview_url || '[127.0.0.1](http://127.0.0.1:8000/v1/wp-preview)', '_blank');
                if (typeof toast==='function') toast('Preview aperta!','success');
            }
        } catch(err) {
            if (typeof toast==='function') toast('Errore preview: '+err.message,'error');
        }
    },

    // ── DOWNLOAD ZIP ─────────────────────────────────────────────────────────
    async downloadThemeZip() {
        const files = this.state.files;
        const slug  = (this.state.planJSON?.theme_slug||'hydra-theme').toLowerCase().replace(/\s+/g,'-');
        if (!files || !Object.keys(files).length) { if(typeof toast==='function') toast('Nessun file','error'); return; }
        if (typeof JSZip==='undefined') {
            await new Promise((res,rej)=>{const s=document.createElement('script');s.src='[cdnjs.cloudflare.com](https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js)';s.onload=res;s.onerror=rej;document.head.appendChild(s);})
              .catch(()=>{ this._downloadAllSeparate(); return; });
        }
        try {
            const zip=new JSZip(); const dir=zip.folder(slug);
            for(const [fn,c] of Object.entries(files)) dir.file(fn,c);
            dir.file('INSTALL.txt',`TEMA: ${this.state.planJSON?.theme_name}\n\n1. Carica ZIP in WP Admin → Aspetto → Temi\n2. Oppure estrai in wp-content/themes/${slug}/\n\nFile:\n${Object.keys(files).map(f=>'  - '+f).join('\n')}\n\nHydra WP Theme Forge v3.0`);
            const blob=await zip.generateAsync({type:'blob',compression:'DEFLATE'});
            const url=URL.createObjectURL(blob);
            const a=Object.assign(document.createElement('a'),{href:url,download:`${slug}.zip`});
            document.body.appendChild(a);a.click();document.body.removeChild(a);URL.revokeObjectURL(url);
            if(typeof toast==='function') toast(`✅ ${slug}.zip scaricato`,'success');
        } catch(err) { this._downloadAllSeparate(); }
    },

    // ── UTILITIES ────────────────────────────────────────────────────────────
    _downloadSingleFile(filename) {
        const c=this.state.files[filename]; if(!c) return;
        const blob=new Blob([c],{type:(filename.endsWith('.css')?'text/css':'application/x-php')+';charset=utf-8'});
        const url=URL.createObjectURL(blob);
        const a=Object.assign(document.createElement('a'),{href:url,download:filename});
        document.body.appendChild(a);a.click();document.body.removeChild(a);URL.revokeObjectURL(url);
        if(typeof toast==='function') toast(`Scaricato: ${filename}`,'success');
    },

    _downloadAllSeparate() {
        const fns=Object.keys(this.state.files); let i=0;
        const next=()=>{ if(i<fns.length){this._downloadSingleFile(fns[i++]);setTimeout(next,3000);} };
        next(); if(typeof toast==='function') toast(`Download ${fns.length} file...`,'info');
    },

    async _callAI(fullMsg, convSuffix) {
        const model=(document.getElementById('model-selector')?.value)||'sonnet';
        const convId=`pipeline_wp_${convSuffix}_${this.state.sessionId}`;
        for(let attempt=1;attempt<=3;attempt++){
            try{
                const res=await fetch('/v1/chat/completions',{method:'POST',headers:{'Content-Type':'application/json'},
                    body:JSON.stringify({model,messages:[{role:'user',content:fullMsg}],conversation_id:convId})});
                if(!res.ok) throw new Error(`HTTP ${res.status}`);
                const data=await res.json();
                const content=data?.choices?.[0]?.message?.content||data?.answer||'';
                if(!content) throw new Error('Risposta vuota');
                return content;
            }catch(err){
                if(attempt===3) throw new Error(`AI fallita: ${err.message}`);
                this._log(`  ⚠️ Retry ${attempt}/3 — Attesa server occupato...`);
                await new Promise(r=>setTimeout(r, 50000 * attempt));
            }
        }
    },

    _extractJSON(text) {
        if(!text) return null;
        let s=text.replace(/```json\s*/gi,'').replace(/```\s*/g,'').trim();
        const start=s.indexOf('{'); if(start===-1) return null;
        let depth=0,inStr=false,esc=false,end=-1;
        for(let i=start;i<s.length;i++){
            const c=s[i];
            if(esc){esc=false;continue;} if(c==='\\'&&inStr){esc=true;continue;}
            if(c==='"'){inStr=!inStr;continue;}
            if(!inStr){if(c==='{')depth++;else if(c==='}'){depth--;if(!depth){end=i;break;}}}
        }
        const raw=end!==-1?s.substring(start,end+1):s;

        // Tentativo 1: parse diretto
        try{return JSON.parse(raw);}catch(e){}

        // Tentativo 2: sanifica i caratteri di controllo DENTRO le stringhe JSON
        // (newline/tab/CR letterali — prodotti da LLM con instructions_for_agent multiriga)
        const sanitize=(str)=>{
            let out='',inS=false,es=false;
            for(let i=0;i<str.length;i++){
                const c=str[i];
                if(es){out+=c;es=false;continue;}
                if(c==='\\'&&inS){out+=c;es=true;continue;}
                if(c==='"'){inS=!inS;out+=c;continue;}
                if(inS){
                    if(c==='\n'){out+='\\n';continue;}
                    if(c==='\r'){out+='\\r';continue;}
                    if(c==='\t'){out+='\\t';continue;}
                    // Rimuovi altri caratteri di controllo (U+0000–U+001F)
                    if(c.charCodeAt(0)<0x20){continue;}
                }
                out+=c;
            }
            return out;
        };
        try{return JSON.parse(sanitize(raw));}catch(e){}

        // Tentativo 3: rimozione aggressiva senza scanner (fallback di emergenza)
        try{
            const brute=raw
                .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F]/g,'')
                .replace(/(?<!\\)\n/g,'\\n')
                .replace(/(?<!\\)\r/g,'\\r')
                .replace(/(?<!\\)\t/g,'\\t');
            return JSON.parse(brute);
        }catch(e){}

        return null;
    },

   _extractFileContent(text, filename) {
        if(!text) return '';
        text = text.trim();

        // 1. Rimuovi eventuale testo introduttivo prima del codice reale
        //    (es. "Ecco il file functions.php:\n\n```php\n...")
        const introPatterns = [
            /^[^\n`<{/]{0,200}?\n+(```|<\?php|\/\*|@import)/s,
        ];

        // 2. Estrai da blocchi markdown con backtick — prendi il più lungo
        const codeBlockMatches = [];
        const langPatterns = ['php','css','javascript','js','html','text',''];
        for(const lang of langPatterns){
            const re = lang
                ? new RegExp('```'+lang+'(?:\\s*\\[[^\\]]*\\])?\\s*\\n?([\\s\\S]*?)\\n?```','gi')
                : /```\s*\n?([\s\S]*?)\n?```/gi;
            for(const m of text.matchAll(re)){
                if(m[1] && m[1].trim().length > 80) codeBlockMatches.push(m[1].trim());
            }
        }
        if(codeBlockMatches.length > 0){
            return codeBlockMatches.reduce((a,b) => b.length > a.length ? b : a);
        }

        // 3. Rimuovi demarcatori Hydra Canvas / use.ai UI artifacts
        text = text
            .replace(/Renderizza Live in Hydra Canvas[\s\S]*$/i,'')
            .replace(/<<<FILE:[^>]+>>>/g,'')
            .replace(/<<<FINE FILE:[^>]+>>>/g,'')
            .replace(/\[blocked\]/g,'')
            .replace(/^(none|text|Copia|Salva)\s*$/gm,'')
            .trim();

        // 4. Rimozione righe parassite all'inizio (testo prima del codice)
        const lines = text.split('\n');
        let startIdx = 0;
        for(let i=0; i<Math.min(lines.length, 5); i++){
            const l = lines[i].trim();
            // Salta righe non-codice: testo in prosa o frasi introduttive
            const isCodeLine = l.startsWith('<?') || l.startsWith('/*') || l.startsWith('//') ||
                               l.startsWith('@import') || l.startsWith(':root') || l.startsWith('*') ||
                               l.startsWith('#') || l.startsWith('.') || l === '';
            if(!isCodeLine && l.length > 0 && l.length < 200 && !l.includes('{') && !l.includes('(')){
                startIdx = i + 1;
            } else {
                break;
            }
        }
        if(startIdx > 0) text = lines.slice(startIdx).join('\n').trim();

        // 5. Verifica che l'output abbia senso per il tipo di file
        if(filename.endsWith('.php') && !text.startsWith('<?')){
            // Cerca il primo <?php nel testo
            const phpStart = text.indexOf('<?php');
            if(phpStart > 0) text = text.slice(phpStart);
            else if(text.indexOf('<?') > 0) text = text.slice(text.indexOf('<?'));
        }
        if(filename.endsWith('.css')){
            const cssStart = Math.min(
                text.indexOf('/*') > -1 ? text.indexOf('/*') : Infinity,
                text.indexOf('@import') > -1 ? text.indexOf('@import') : Infinity,
                text.indexOf(':root') > -1 ? text.indexOf(':root') : Infinity
            );
            if(cssStart > 0 && cssStart !== Infinity) text = text.slice(cssStart);
        }

        return text;
    },

    _log(msg) {
        if(typeof appendEventLog==='function'){appendEventLog(msg);return;}
        const el=this.state.logEl;
        if(el){
            const p=document.createElement('p');
            p.className=msg.includes('✅')||msg.includes('🎉')?'text-green-400':msg.includes('⚠️')||msg.includes('❌')?'text-yellow-400':msg.includes('🤖')||msg.includes('🎨')||msg.includes('🔍')?'text-cyan-400':'text-zinc-500';
            p.textContent=msg; el.appendChild(p); el.scrollTop=el.scrollHeight;
        }
        console.log('[WPForge]',msg);
    },

    _esc(s){return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');},
};
window.Webpipeline = Webpipeline;
// Fine Webpipeline v3.0