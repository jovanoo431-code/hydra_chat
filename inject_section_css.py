
import re

SECTION_CSS = """
/* ============================================================
   VERTICALFORCE — SECTION COMPONENT CSS
   Injected layout CSS for all page sections
   ============================================================ */

/* ─── NAV ───────────────────────────────────────────────── */
.nav-wrapper {
  position: fixed;
  top: 0; left: 0; right: 0;
  height: var(--nav-height, 64px);
  background: rgba(10,10,10,0.92);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-surface-mid, #1C1C1C);
  z-index: var(--z-nav, 1000);
  display: flex;
  align-items: center;
}
.nav-inner {
  width: 100%;
  max-width: 1440px;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}
.nav-logo {
  display: flex;
  flex-direction: column;
  line-height: 1;
  text-decoration: none;
}
.nav-logo__brand {
  display: flex;
  flex-direction: column;
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 18px;
  letter-spacing: 4px;
  color: var(--color-text, #F5F5F0);
}
.nav-logo__vertical { color: var(--color-primary, #D90429); }
.nav-logo__force    { color: var(--color-text, #F5F5F0); }
.nav-logo__sub {
  font-family: var(--font-mono, 'JetBrains Mono', monospace);
  font-size: 8px;
  letter-spacing: 3px;
  color: var(--color-accent-steel, #8D99AE);
  text-transform: uppercase;
  margin-top: 2px;
}
.nav-desktop {
  display: flex;
  align-items: center;
  gap: 32px;
}
.nav-link {
  font-family: var(--font-mono, monospace);
  font-size: 11px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--color-accent-steel, #8D99AE);
  text-decoration: none;
  transition: color 200ms ease;
  position: relative;
}
.nav-link:hover { color: var(--color-text, #F5F5F0); }
.nav-link::after {
  content: '';
  position: absolute;
  bottom: -4px; left: 0;
  width: 0; height: 1px;
  background: var(--color-primary, #D90429);
  transition: width 200ms ease;
}
.nav-link:hover::after, .nav-link.active::after { width: 100%; }
.nav-cta {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: #fff;
  background: var(--color-primary, #D90429);
  padding: 10px 20px;
  text-decoration: none;
  transition: background 200ms ease;
  white-space: nowrap;
}
.nav-cta:hover { background: var(--color-danger, #FF0A0A); color: #fff; }
.hamburger { display: none; }

/* ─── HERO MAIN ──────────────────────────────────────────── */
.hero-wrapper {
  position: relative;
  min-height: 100vh;
  padding-top: var(--nav-height, 64px);
  background: var(--color-bg, #0A0A0A);
  display: grid;
  overflow: hidden;
}
.hero-bg-number {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(200px, 30vw, 500px);
  color: transparent;
  -webkit-text-stroke: 1px rgba(217,4,41,0.08);
  pointer-events: none;
  user-select: none;
  white-space: nowrap;
  line-height: 1;
}
.hero-grid {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 0;
  min-height: calc(100vh - var(--nav-height, 64px));
  max-width: 1440px;
  margin: 0 auto;
  width: 100%;
  padding: 0 32px;
  align-items: center;
}
.hero-content { padding: 80px 0; }
.hero-label {
  font-family: var(--font-mono, monospace);
  font-size: 11px;
  letter-spacing: 6px;
  color: var(--color-primary, #D90429);
  text-transform: uppercase;
  display: block;
  margin-bottom: 24px;
}
.hero-title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(80px, 12vw, 180px);
  line-height: 0.9;
  color: var(--color-text, #F5F5F0);
  text-transform: uppercase;
  margin-bottom: 32px;
}
.hero-title span { display: block; }
.hero-title .accent { color: var(--color-primary, #D90429); }
.hero-subtitle {
  font-family: var(--font-body, 'Inter', sans-serif);
  font-size: 16px;
  line-height: 1.7;
  color: var(--color-accent-steel, #8D99AE);
  max-width: 520px;
  margin-bottom: 40px;
}
.hero-cta-group { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 64px; }
.hero-cta-primary, .hero-cta-secondary {
  font-family: var(--font-mono, monospace);
  font-size: 11px;
  letter-spacing: 3px;
  text-transform: uppercase;
  padding: 14px 28px;
  text-decoration: none;
  transition: all 200ms ease;
  white-space: nowrap;
}
.hero-cta-primary {
  background: var(--color-primary, #D90429);
  color: #fff;
}
.hero-cta-primary:hover { background: var(--color-danger, #FF0A0A); color: #fff; }
.hero-cta-secondary {
  border: 1px solid rgba(255,255,255,0.2);
  color: var(--color-text, #F5F5F0);
}
.hero-cta-secondary:hover { border-color: var(--color-primary, #D90429); color: var(--color-primary, #D90429); }
.hero-stats-row { display: flex; gap: 40px; flex-wrap: wrap; }
.hero-stat { display: flex; flex-direction: column; gap: 4px; }
.hero-stat__number {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(32px, 4vw, 56px);
  line-height: 1;
  color: var(--color-text, #F5F5F0);
}
.hero-stat__label {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
}
.hero-stat-sep {
  width: 1px;
  background: var(--color-surface-mid, #1C1C1C);
  align-self: stretch;
}
.hero-visual {
  height: calc(100vh - var(--nav-height, 64px));
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  border-left: 1px solid var(--color-surface-mid, #1C1C1C);
}
.hero-scroll-indicator {
  position: absolute;
  bottom: 40px;
  left: 32px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}
.hero-scroll-indicator span {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
}
.hero-scroll-arrow {
  width: 1px;
  height: 48px;
  background: linear-gradient(to bottom, var(--color-primary, #D90429), transparent);
  animation: arrow-bounce 1.8s ease infinite;
}

/* ─── TICKER STRIP ───────────────────────────────────────── */
.ticker-wrapper {
  background: var(--color-primary, #D90429);
  padding: 14px 0;
  overflow: hidden;
  border-top: 1px solid rgba(255,255,255,0.1);
  border-bottom: 1px solid rgba(0,0,0,0.3);
}
.ticker-inner {
  display: flex;
  white-space: nowrap;
  animation: marquee-flow 30s linear infinite;
  will-change: transform;
  gap: 0;
}
.ticker-inner:hover { animation-play-state: paused; }
.ticker-item {
  font-family: var(--font-mono, monospace);
  font-size: 11px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: #fff;
  padding: 0 32px;
  flex-shrink: 0;
}

/* ─── INTRO STATEMENT ────────────────────────────────────── */
.intro-wrapper {
  padding: 120px 32px;
  background: var(--color-surface, #111111);
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
}
.intro-inner {
  max-width: 1440px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 80px;
  align-items: start;
}
.intro-label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 6px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  display: block;
  margin-bottom: 16px;
}
.intro-section-num {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 120px;
  line-height: 1;
  color: transparent;
  -webkit-text-stroke: 1px var(--color-surface-mid, #1C1C1C);
}
.intro-right {}
.intro-title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(40px, 5vw, 72px);
  line-height: 1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
  margin-bottom: 32px;
}
.intro-body {
  font-size: 16px;
  line-height: 1.8;
  color: var(--color-accent-steel, #8D99AE);
  max-width: 60ch;
  margin-bottom: 56px;
}
.intro-pillars {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 32px;
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
  padding-top: 40px;
}
.intro-pillar { display: flex; flex-direction: column; gap: 12px; }
.intro-pillar__icon {
  width: 40px; height: 40px;
  border: 1px solid var(--color-surface-mid, #1C1C1C);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.intro-pillar__icon svg { width: 20px; height: 20px; stroke: var(--color-primary, #D90429); fill: none; stroke-width: 1.5; }
.intro-pillar__title {
  font-family: var(--font-sub-display, 'Barlow Condensed', sans-serif);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.intro-pillar__text {
  font-size: 13px;
  line-height: 1.6;
  color: var(--color-accent-steel, #8D99AE);
  max-width: none;
}

/* ─── PRODUCT CATEGORIES ─────────────────────────────────── */
.products-wrapper {
  padding: 120px 32px;
  background: var(--color-bg, #0A0A0A);
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
}
.products-inner { max-width: 1440px; margin: 0 auto; }
.products-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 64px;
  gap: 32px;
}
.products-header__label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 6px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  display: block;
  margin-bottom: 12px;
}
.products-header__title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(40px, 5vw, 72px);
  line-height: 1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.products-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 3px;
}
.product-card {
  background: var(--color-surface, #111111);
  padding: 32px;
  border-top: 3px solid transparent;
  transition: border-top-color 250ms ease, transform 250ms ease;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.product-card:hover { border-top-color: var(--color-primary, #D90429); transform: translateY(-4px); }
.product-card__type-badge {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  border: 1px solid var(--color-primary, #D90429);
  padding: 4px 10px;
  display: inline-block;
  width: fit-content;
}
.product-card__image {
  width: 100%;
  height: 200px;
  background: var(--color-surface-mid, #1C1C1C);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.product-card__image-placeholder {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 48px;
  color: var(--color-surface-mid, #1C1C1C);
  letter-spacing: 4px;
}
.product-card__code {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 3px;
  color: var(--color-text-muted, #6B6B6B);
  text-transform: uppercase;
}
.product-card__name {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 28px;
  line-height: 1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.product-card__specs { display: flex; flex-direction: column; gap: 8px; }
.product-spec {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 0;
  border-bottom: 1px solid var(--color-surface-mid, #1C1C1C);
}
.product-spec__label {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
}
.product-spec__value {
  font-family: var(--font-sub-display, 'Barlow Condensed', sans-serif);
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text, #F5F5F0);
}
.product-card__cta {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: auto;
  transition: gap 200ms ease;
}
.product-card__cta:hover { gap: 16px; color: var(--color-primary, #D90429); }

/* ─── STATS DIVIDER ──────────────────────────────────────── */
.stats-wrapper {
  padding: 80px 32px;
  background: var(--color-primary, #D90429);
  border-top: 1px solid rgba(255,255,255,0.1);
}
.stats-inner {
  max-width: 1440px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
}
.stat-item {
  padding: 40px;
  border-right: 1px solid rgba(255,255,255,0.15);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}
.stat-item:last-child { border-right: none; }
.stat-item__number {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(48px, 6vw, 80px);
  line-height: 1;
  color: #fff;
}
.stat-item__label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: rgba(255,255,255,0.7);
}
.stat-item__desc {
  font-size: 13px;
  color: rgba(255,255,255,0.5);
  max-width: none;
  line-height: 1.5;
}

/* ─── SOLUTIONS EDITORIAL ────────────────────────────────── */
.solutions-wrapper {
  padding: 120px 32px;
  background: var(--color-surface, #111111);
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
}
.solutions-inner { max-width: 1440px; margin: 0 auto; }
.solutions-header { margin-bottom: 64px; }
.solutions-label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 6px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  display: block;
  margin-bottom: 12px;
}
.solutions-title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(40px, 5vw, 72px);
  line-height: 1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.solutions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 3px;
}
.solution-card {
  background: var(--color-bg, #0A0A0A);
  padding: 48px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  border-top: 3px solid transparent;
  transition: border-top-color 300ms ease;
}
.solution-card:hover { border-top-color: var(--color-primary, #D90429); }
.solution-card__num {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 80px;
  line-height: 1;
  color: transparent;
  -webkit-text-stroke: 1px var(--color-surface-mid, #1C1C1C);
}
.solution-card__icon-row {
  display: flex;
  align-items: center;
  gap: 16px;
}
.solution-card__icon {
  width: 48px; height: 48px;
  border: 1px solid var(--color-surface-mid, #1C1C1C);
  display: flex; align-items: center; justify-content: center;
}
.solution-card__icon svg { width: 24px; height: 24px; stroke: var(--color-primary, #D90429); fill: none; stroke-width: 1.5; }
.solution-card__category {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
}
.solution-card__title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(24px, 3vw, 40px);
  line-height: 1.1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.solution-card__text {
  font-size: 14px;
  line-height: 1.7;
  color: var(--color-accent-steel, #8D99AE);
  max-width: none;
}
.solution-card__link {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: auto;
  transition: gap 200ms ease;
}
.solution-card__link:hover { gap: 16px; color: var(--color-primary, #D90429); }

/* ─── TESTIMONIALS ───────────────────────────────────────── */
.testimonials-wrapper {
  padding: 120px 32px;
  background: var(--color-bg, #0A0A0A);
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
}
.testimonials-inner { max-width: 1440px; margin: 0 auto; }
.testimonials-label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 6px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  display: block;
  margin-bottom: 12px;
}
.testimonials-title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(40px, 5vw, 72px);
  line-height: 1;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
  margin-bottom: 64px;
}
.testimonials-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 3px;
}
.testimonial-card {
  background: var(--color-surface, #111111);
  padding: 40px;
  border-left: 4px solid transparent;
  transition: border-left-color 300ms ease;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.testimonial-card:hover { border-left-color: var(--color-primary, #D90429); }
.testimonial-quote {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 48px;
  color: var(--color-primary, #D90429);
  line-height: 1;
}
.testimonial-text {
  font-size: 14px;
  line-height: 1.7;
  color: var(--color-accent-steel, #8D99AE);
  font-style: italic;
  max-width: none;
}
.testimonial-author { margin-top: auto; }
.testimonial-author__name {
  font-family: var(--font-sub-display, 'Barlow Condensed', sans-serif);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--color-text, #F5F5F0);
}
.testimonial-author__role {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
  margin-top: 4px;
}

/* ─── CTA FOOTER BAND ────────────────────────────────────── */
.cta-band-wrapper {
  padding: 120px 32px;
  background: var(--color-primary, #D90429);
  text-align: center;
  position: relative;
  overflow: hidden;
}
.cta-band-watermark {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(200px, 30vw, 400px);
  color: rgba(0,0,0,0.08);
  pointer-events: none;
  white-space: nowrap;
  line-height: 1;
}
.cta-band-inner { position: relative; z-index: 1; max-width: 800px; margin: 0 auto; }
.cta-band-label {
  font-family: var(--font-mono, monospace);
  font-size: 10px;
  letter-spacing: 6px;
  text-transform: uppercase;
  color: rgba(255,255,255,0.7);
  display: block;
  margin-bottom: 24px;
}
.cta-band-title {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: clamp(48px, 8vw, 120px);
  line-height: 0.9;
  text-transform: uppercase;
  color: #fff;
  margin-bottom: 48px;
}
.cta-band-actions { display: flex; gap: 16px; justify-content: center; flex-wrap: wrap; }
.cta-band-primary, .cta-band-secondary {
  font-family: var(--font-mono, monospace);
  font-size: 11px;
  letter-spacing: 3px;
  text-transform: uppercase;
  padding: 16px 32px;
  text-decoration: none;
  transition: all 200ms ease;
}
.cta-band-primary {
  background: #fff;
  color: var(--color-primary, #D90429);
}
.cta-band-primary:hover { background: var(--color-bg, #0A0A0A); color: #fff; }
.cta-band-secondary {
  border: 1px solid rgba(255,255,255,0.4);
  color: #fff;
}
.cta-band-secondary:hover { border-color: #fff; background: rgba(255,255,255,0.1); color: #fff; }

/* ─── FOOTER ─────────────────────────────────────────────── */
.footer-wrapper {
  padding: 80px 32px 40px;
  background: var(--color-surface, #111111);
  border-top: 1px solid var(--color-surface-mid, #1C1C1C);
}
.footer-inner { max-width: 1440px; margin: 0 auto; }
.footer-top {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr);
  gap: 64px;
  margin-bottom: 64px;
  padding-bottom: 64px;
  border-bottom: 1px solid var(--color-surface-mid, #1C1C1C);
}
.footer-brand {}
.footer-logo {
  font-family: var(--font-display, 'Bebas Neue', sans-serif);
  font-size: 32px;
  letter-spacing: 4px;
  color: var(--color-text, #F5F5F0);
  text-decoration: none;
  display: inline-block;
  margin-bottom: 16px;
}
.footer-logo span { color: var(--color-primary, #D90429); }
.footer-tagline {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
  line-height: 1.6;
  max-width: none;
}
.footer-col-title {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: var(--color-primary, #D90429);
  margin-bottom: 20px;
  display: block;
}
.footer-col-links { display: flex; flex-direction: column; gap: 12px; }
.footer-link {
  font-family: var(--font-sub-display, 'Barlow Condensed', sans-serif);
  font-size: 14px;
  font-weight: 500;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: var(--color-accent-steel, #8D99AE);
  text-decoration: none;
  transition: color 200ms ease;
  position: relative;
  padding-left: 0;
}
.footer-link:hover { color: var(--color-text, #F5F5F0); }
.footer-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}
.footer-copyright {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
  max-width: none;
}
.footer-legal {
  display: flex;
  gap: 24px;
}
.footer-legal a {
  font-family: var(--font-mono, monospace);
  font-size: 9px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--color-text-muted, #6B6B6B);
  text-decoration: none;
  transition: color 200ms ease;
}
.footer-legal a:hover { color: var(--color-primary, #D90429); }

/* ─── CUSTOM CURSOR ──────────────────────────────────────── */
.cursor-dot, .cursor-ring {
  position: fixed; top: 0; left: 0;
  pointer-events: none;
  z-index: 99999;
  transform: translate(-50%, -50%);
  will-change: transform;
}
.cursor-dot  { width: 6px; height: 6px; background: var(--color-primary, #D90429); }
.cursor-ring {
  width: 28px; height: 28px;
  border: 1.5px solid var(--color-primary, #D90429);
  transition: width 200ms, height 200ms, opacity 200ms;
  opacity: 0.6;
}

/* ─── BODY PADDING (nav fixed) ───────────────────────────── */
body { padding-top: 0; }

/* ─── RESPONSIVE ─────────────────────────────────────────── */
@media (max-width: 1024px) {
  .intro-inner { grid-template-columns: 1fr; gap: 40px; }
  .intro-section-num { display: none; }
  .products-grid { grid-template-columns: repeat(2, 1fr); }
  .stats-inner { grid-template-columns: repeat(2, 1fr); }
  .stat-item { border-bottom: 1px solid rgba(255,255,255,0.15); }
  .testimonials-grid { grid-template-columns: repeat(2, 1fr); }
  .footer-top { grid-template-columns: 1fr 1fr; gap: 40px; }
}
@media (max-width: 768px) {
  .hero-grid { grid-template-columns: 1fr; padding: 40px 24px; }
  .hero-visual { display: none; }
  .products-grid { grid-template-columns: 1fr; }
  .solutions-grid { grid-template-columns: 1fr; }
  .testimonials-grid { grid-template-columns: 1fr; }
  .stats-inner { grid-template-columns: 1fr 1fr; }
  .footer-top { grid-template-columns: 1fr; gap: 32px; }
  .intro-pillars { grid-template-columns: 1fr; }
  .nav-desktop { display: none; }
  .hamburger { display: flex; }
  .intro-wrapper, .products-wrapper, .solutions-wrapper, .testimonials-wrapper, .cta-band-wrapper, .footer-wrapper {
    padding-left: 24px; padding-right: 24px;
  }
}
"""

with open('c:/Users/Dorde/Desktop/hydra_chat_project/ciao_aggiustato.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and remove duplicate block (the first minified line 11 in <style>)
# Also deduplicate the body sections (there are duplicate sections from old script)
import re

# Find all section comments in body and deduplicate
body_match = re.search(r'(<body>)(.*?)(</body>)', content, re.DOTALL)
if body_match:
    body_content = body_match.group(2)
    # Find unique sections (first occurrence wins)
    seen = set()
    new_body = ''
    # Split by section comments
    parts = re.split(r'(<!-- Section: [^>]+ -->)', body_content)
    i = 0
    while i < len(parts):
        part = parts[i]
        sect_match = re.match(r'<!-- Section: ([^>]+) -->', part)
        if sect_match:
            sec_name = sect_match.group(1).strip()
            if sec_name not in seen:
                seen.add(sec_name)
                new_body += part
                if i + 1 < len(parts):
                    new_body += parts[i + 1]
                    i += 2
                    continue
        else:
            new_body += part
        i += 1
    content = content[:body_match.start(2)] + new_body + content[body_match.end(2):]

# Inject section CSS just before </style>
style_end = content.rfind('</style>')
if style_end != -1:
    content = content[:style_end] + '\n' + SECTION_CSS + '\n' + content[style_end:]
    print(f"Injected {len(SECTION_CSS)} chars of section CSS")
else:
    print("ERROR: </style> not found!")

# Also add cursor JS and IntersectionObserver just before </body>
cursor_js = """
<div class="cursor-dot" id="cursor-dot"></div>
<div class="cursor-ring" id="cursor-ring"></div>
<script>
  (function(){
    const dot = document.getElementById('cursor-dot');
    const ring = document.getElementById('cursor-ring');
    let rx=0, ry=0;
    document.addEventListener('mousemove', function(e){
      dot.style.transform = 'translate('+e.clientX+'px, '+e.clientY+'px) translate(-50%,-50%)';
      rx += (e.clientX - rx) * 0.12;
      ry += (e.clientY - ry) * 0.12;
      ring.style.transform = 'translate('+rx+'px, '+ry+'px) translate(-50%,-50%)';
    });
    // Intersection Observer for reveal animations
    const io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){ if(e.isIntersecting) e.target.classList.add('is-visible'); });
    }, {threshold:0.15});
    document.querySelectorAll('.reveal-up,.reveal-fade,.reveal-left,.reveal-right,.reveal-clip,.reveal-scale').forEach(function(el){ io.observe(el); });
  })();
</script>
"""

body_close = content.rfind('</body>')
if body_close != -1:
    content = content[:body_close] + cursor_js + content[body_close:]

with open('c:/Users/Dorde/Desktop/hydra_chat_project/ciao_aggiustato.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! File saved.")
