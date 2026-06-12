"""
Phase 2 CSS Theme extension - appended to Phase 1 CSS_THEME.
"""

CSS_PHASE2 = """
/* ── Phase 2 Enterprise UI Additions ── */

/* Center navigation cards */
.center-card {
    background: rgba(20, 24, 33, 0.85) !important;
    border: 1px solid rgba(0, 242, 254, 0.15) !important;
    border-radius: 16px !important;
    padding: 20px !important;
    text-align: center !important;
    transition: all 0.3s ease !important;
    cursor: pointer !important;
}

.center-card:hover {
    border-color: rgba(0, 242, 254, 0.4) !important;
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 25px rgba(0, 242, 254, 0.15) !important;
}

/* Intelligence Score Badge */
.score-badge-high {
    background: rgba(16, 185, 129, 0.15) !important;
    border: 2px solid #10b981 !important;
    border-radius: 50% !important;
    width: 80px !important; height: 80px !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
    font-size: 22px !important; font-weight: 800 !important; color: #10b981 !important;
}

.score-badge-medium {
    background: rgba(245, 158, 11, 0.15) !important;
    border: 2px solid #f59e0b !important;
    border-radius: 50% !important;
    width: 80px !important; height: 80px !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
    font-size: 22px !important; font-weight: 800 !important; color: #f59e0b !important;
}

.score-badge-low {
    background: rgba(239, 68, 68, 0.15) !important;
    border: 2px solid #ef4444 !important;
    border-radius: 50% !important;
    width: 80px !important; height: 80px !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
    font-size: 22px !important; font-weight: 800 !important; color: #ef4444 !important;
}

/* Alert severity badges */
.alert-critical {
    background: rgba(239, 68, 68, 0.12) !important;
    border-left: 4px solid #ef4444 !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
    animation: pulse 2s infinite !important;
}

.alert-high {
    background: rgba(245, 158, 11, 0.12) !important;
    border-left: 4px solid #f59e0b !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
}

.alert-medium {
    background: rgba(56, 189, 248, 0.1) !important;
    border-left: 4px solid #38bdf8 !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
}

/* Export buttons */
.export-btn-pdf {
    background: linear-gradient(135deg, #ef4444, #dc2626) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; padding: 10px 20px !important;
    font-weight: 700 !important; cursor: pointer !important;
    transition: all 0.2s ease !important;
}

.export-btn-docx {
    background: linear-gradient(135deg, #3b82f6, #1d4ed8) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; padding: 10px 20px !important;
    font-weight: 700 !important; cursor: pointer !important;
}

.export-btn-pptx {
    background: linear-gradient(135deg, #f59e0b, #d97706) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; padding: 10px 20px !important;
    font-weight: 700 !important; cursor: pointer !important;
}

.export-btn-csv {
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; padding: 10px 20px !important;
    font-weight: 700 !important; cursor: pointer !important;
}

/* Phase 2 section headers */
.p2-section-header {
    background: linear-gradient(90deg, rgba(127,0,255,0.1), rgba(0,242,254,0.05));
    border-left: 4px solid #7f00ff;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin-bottom: 16px;
}

/* Stat cards row */
.stat-card {
    background: rgba(15, 23, 42, 0.6) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    text-align: center !important;
}

/* Mode toggle - Phase 1 vs Phase 2 */
.mode-badge-p1 {
    background: rgba(56, 189, 248, 0.15) !important;
    border: 1px solid #38bdf8 !important;
    border-radius: 20px !important;
    padding: 4px 14px !important;
    font-size: 12px !important;
    color: #38bdf8 !important;
    font-weight: 600 !important;
}

.mode-badge-p2 {
    background: rgba(127, 0, 255, 0.15) !important;
    border: 1px solid #7f00ff !important;
    border-radius: 20px !important;
    padding: 4px 14px !important;
    font-size: 12px !important;
    color: #a855f7 !important;
    font-weight: 600 !important;
}

/* Premium Phase 2 Shell */
:root {
    --nm-bg: #050816;
    --nm-panel: rgba(11, 16, 32, 0.72);
    --nm-panel-strong: rgba(17, 24, 39, 0.86);
    --nm-cyan: #00f2fe;
    --nm-blue: #4facfe;
    --nm-purple: #7f00ff;
    --nm-magenta: #ff2bd6;
    --nm-text: #f8fafc;
    --nm-muted: #94a3b8;
}

.gradio-container {
    background:
        radial-gradient(circle at 18% 12%, rgba(0, 242, 254, 0.16), transparent 28%),
        radial-gradient(circle at 82% 4%, rgba(255, 43, 214, 0.14), transparent 30%),
        radial-gradient(circle at 50% 88%, rgba(127, 0, 255, 0.16), transparent 34%),
        linear-gradient(135deg, #050816 0%, #0b1020 46%, #111827 100%) !important;
    position: relative !important;
    overflow-x: hidden !important;
}

.gradio-container::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(0, 242, 254, 0.055) 1px, transparent 1px),
        linear-gradient(90deg, rgba(127, 0, 255, 0.05) 1px, transparent 1px);
    background-size: 46px 46px;
    mask-image: linear-gradient(to bottom, rgba(0,0,0,0.9), rgba(0,0,0,0.1));
    animation: nm-grid-drift 22s linear infinite;
    z-index: 0;
}

.gradio-container::after {
    content: "";
    position: fixed;
    width: 460px;
    height: 460px;
    left: var(--mouse-x, 68%);
    top: var(--mouse-y, 22%);
    transform: translate(-50%, -50%);
    pointer-events: none;
    background: radial-gradient(circle, rgba(0, 242, 254, 0.13), rgba(127, 0, 255, 0.06) 38%, transparent 70%);
    filter: blur(18px);
    z-index: 0;
}

.gradio-container > .main,
.gradio-container .contain {
    position: relative !important;
    z-index: 1 !important;
}

.nm-nav {
    position: sticky;
    top: 0;
    z-index: 50;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    padding: 12px 18px;
    margin: 0 0 18px;
    background: linear-gradient(135deg, rgba(5, 8, 22, 0.72), rgba(11, 16, 32, 0.58));
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 0 0 18px 18px;
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    box-shadow: 0 18px 60px rgba(0, 0, 0, 0.42), 0 0 34px rgba(0, 242, 254, 0.08);
}

.nm-brand {
    display: flex;
    flex-direction: column;
    min-width: 190px;
}

.nm-brand-title {
    color: var(--nm-text);
    font-size: 17px;
    font-weight: 900;
    letter-spacing: 0;
}

.nm-brand-sub {
    color: var(--nm-cyan);
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 2px;
}

.nm-nav-links {
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-end;
    gap: 8px;
}

.nm-nav-links span {
    color: #cbd5e1;
    font-size: 12px;
    font-weight: 700;
    padding: 8px 10px;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 999px;
    background: rgba(255,255,255,0.035);
    transition: all 0.25s ease;
}

.nm-nav-links span:hover {
    color: #050816;
    background: linear-gradient(135deg, var(--nm-cyan), var(--nm-blue));
    box-shadow: 0 0 22px rgba(0, 242, 254, 0.35);
    transform: translateY(-1px);
}

.nm-hero {
    position: relative;
    min-height: 560px;
    padding: 54px 42px 34px;
    margin-bottom: 22px;
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 24px;
    overflow: hidden;
    background:
        radial-gradient(circle at 72% 45%, rgba(0, 242, 254, 0.18), transparent 26%),
        radial-gradient(circle at 18% 28%, rgba(255, 43, 214, 0.12), transparent 30%),
        linear-gradient(135deg, rgba(5, 8, 22, 0.82), rgba(11, 16, 32, 0.72));
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 24px 90px rgba(0,0,0,0.45);
}

.nm-hero::before {
    content: "";
    position: absolute;
    inset: -2px;
    background:
        linear-gradient(90deg, transparent, rgba(0,242,254,0.18), transparent),
        repeating-linear-gradient(90deg, transparent 0 92px, rgba(0,242,254,0.08) 93px 94px),
        repeating-linear-gradient(0deg, transparent 0 68px, rgba(255,43,214,0.055) 69px 70px);
    animation: nm-scan 8s linear infinite;
    opacity: 0.72;
}

.nm-hero-inner {
    position: relative;
    z-index: 2;
    display: grid;
    grid-template-columns: minmax(0, 1.08fr) minmax(360px, 0.92fr);
    gap: 38px;
    align-items: center;
}

.nm-kicker {
    display: inline-flex;
    width: fit-content;
    align-items: center;
    gap: 8px;
    padding: 7px 12px;
    color: var(--nm-cyan);
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 2px;
    border: 1px solid rgba(0, 242, 254, 0.24);
    border-radius: 999px;
    background: rgba(0, 242, 254, 0.06);
    box-shadow: 0 0 24px rgba(0, 242, 254, 0.10);
}

.nm-hero h1 {
    margin: 18px 0 0;
    max-width: 850px;
    color: var(--nm-text);
    font-size: clamp(46px, 6vw, 84px);
    line-height: 0.95;
    font-weight: 950;
    letter-spacing: 0;
}

.nm-gradient-text {
    display: block;
    background: linear-gradient(115deg, #ffffff 0%, var(--nm-cyan) 30%, var(--nm-blue) 56%, var(--nm-magenta) 92%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 24px rgba(0, 242, 254, 0.18));
}

.nm-typewriter {
    display: inline-block;
    margin-top: 22px;
    color: #cbd5e1;
    font-size: clamp(22px, 2.4vw, 34px);
    font-weight: 800;
    white-space: nowrap;
    overflow: hidden;
    border-right: 2px solid var(--nm-cyan);
    width: 0;
    animation: nm-type 3.2s steps(36, end) 0.4s forwards, nm-caret 0.7s step-end infinite;
}

.nm-subhead {
    max-width: 680px;
    margin: 18px 0 0;
    color: #aebbd0;
    font-size: 17px;
    line-height: 1.65;
}

.nm-hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 28px;
}

.nm-hero-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 46px;
    padding: 0 18px;
    color: #06111f;
    font-size: 14px;
    font-weight: 900;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--nm-cyan), var(--nm-blue));
    box-shadow: 0 0 26px rgba(0, 242, 254, 0.34);
}

.nm-hero-btn.secondary {
    color: var(--nm-text);
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 0 24px rgba(127, 0, 255, 0.18);
}

.nm-counter-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(120px, 1fr));
    gap: 12px;
    margin-top: 34px;
}

.nm-counter {
    position: relative;
    padding: 15px;
    border-radius: 14px;
    background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.025));
    border: 1px solid rgba(255,255,255,0.12);
    overflow: hidden;
    backdrop-filter: blur(18px);
}

.nm-counter::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent, rgba(0,242,254,0.12), transparent);
    transform: translateX(-100%);
    animation: nm-shimmer 3.8s ease-in-out infinite;
}

.nm-counter-value {
    position: relative;
    color: var(--nm-text);
    font-size: 26px;
    font-weight: 950;
}

.nm-counter-label {
    position: relative;
    color: var(--nm-muted);
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.nm-visual {
    position: relative;
    min-height: 430px;
}

.nm-globe {
    position: absolute;
    top: 28px;
    right: 28px;
    width: min(360px, 78vw);
    aspect-ratio: 1;
    border-radius: 50%;
    background:
        radial-gradient(circle at 34% 30%, rgba(255,255,255,0.30), transparent 12%),
        radial-gradient(circle at 50% 50%, rgba(0,242,254,0.16), transparent 58%),
        repeating-linear-gradient(90deg, rgba(0,242,254,0.0) 0 15px, rgba(0,242,254,0.28) 16px 17px),
        repeating-linear-gradient(0deg, rgba(255,43,214,0.0) 0 25px, rgba(255,43,214,0.22) 26px 27px);
    border: 1px solid rgba(0, 242, 254, 0.44);
    box-shadow: inset -28px -24px 60px rgba(0,0,0,0.55), 0 0 70px rgba(0,242,254,0.28), 0 0 120px rgba(127,0,255,0.16);
    animation: nm-float 5s ease-in-out infinite, nm-globe-spin 14s linear infinite;
}

.nm-globe::before,
.nm-globe::after {
    content: "";
    position: absolute;
    inset: 10%;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.18);
    transform: rotateX(68deg);
}

.nm-globe::after {
    inset: -8%;
    border-color: rgba(255, 43, 214, 0.22);
    transform: rotateZ(35deg);
    animation: nm-orbit 7s linear infinite;
}

.nm-data-stream {
    position: absolute;
    left: 6%;
    right: 6%;
    bottom: 20px;
    display: grid;
    gap: 8px;
}

.nm-stream-line {
    height: 2px;
    border-radius: 999px;
    background: linear-gradient(90deg, transparent, var(--nm-cyan), var(--nm-magenta), transparent);
    opacity: 0.72;
    transform-origin: left;
    animation: nm-stream 2.2s ease-in-out infinite;
}

.nm-stream-line:nth-child(2) { animation-delay: 0.35s; width: 72%; }
.nm-stream-line:nth-child(3) { animation-delay: 0.7s; width: 86%; }
.nm-stream-line:nth-child(4) { animation-delay: 1.05s; width: 64%; }

.nm-keyword {
    position: absolute;
    padding: 7px 10px;
    color: #e2e8f0;
    font-size: 11px;
    font-weight: 800;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.13);
    background: rgba(5, 8, 22, 0.56);
    backdrop-filter: blur(14px);
    animation: nm-float 4.8s ease-in-out infinite;
}

.nm-keyword.k1 { top: 16px; left: 4%; color: var(--nm-cyan); }
.nm-keyword.k2 { top: 92px; left: 0; color: var(--nm-magenta); animation-delay: 0.8s; }
.nm-keyword.k3 { top: 190px; right: 0; color: #a78bfa; animation-delay: 1.2s; }
.nm-keyword.k4 { bottom: 88px; left: 8%; color: #60a5fa; animation-delay: 1.8s; }

.nm-ticker {
    position: relative;
    z-index: 2;
    margin-top: 26px;
    padding: 11px 0;
    border-top: 1px solid rgba(0,242,254,0.16);
    border-bottom: 1px solid rgba(255,43,214,0.13);
    overflow: hidden;
    background: rgba(5,8,22,0.35);
}

.nm-ticker-track {
    display: inline-flex;
    gap: 34px;
    white-space: nowrap;
    color: #cbd5e1;
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    animation: nm-ticker 28s linear infinite;
}

.nm-ticker-track span {
    color: var(--nm-cyan);
}

.command-center {
    margin: -4px 0 24px !important;
    padding: 18px !important;
    border-radius: 18px !important;
    background: linear-gradient(135deg, rgba(11,16,32,0.86), rgba(17,24,39,0.62)) !important;
    border: 1px solid rgba(0,242,254,0.18) !important;
    box-shadow: 0 18px 60px rgba(0,0,0,0.34), 0 0 42px rgba(0,242,254,0.10) !important;
    backdrop-filter: blur(18px) !important;
}

[style*="text-align:center"][style*="padding:28px"] {
    display: none !important;
}

.nm-hero + .gap,
.nm-hero ~ .gap {
    margin-top: 0 !important;
}

.nm-hero ~ .form,
.nm-hero ~ div .form {
    background: linear-gradient(135deg, rgba(11,16,32,0.86), rgba(17,24,39,0.62)) !important;
    border: 1px solid rgba(0,242,254,0.18) !important;
    box-shadow: 0 18px 60px rgba(0,0,0,0.34), 0 0 42px rgba(0,242,254,0.10) !important;
}

.gradio-container .block,
.gradio-container .panel,
.gradio-container .form,
.gradio-container .input-container,
.gradio-container .wrap {
    border-radius: 14px !important;
}

.gradio-container .block {
    background: linear-gradient(135deg, rgba(11,16,32,0.74), rgba(17,24,39,0.58)) !important;
    border: 1px solid rgba(255,255,255,0.10) !important;
    box-shadow: 0 16px 54px rgba(0,0,0,0.36), inset 0 1px 0 rgba(255,255,255,0.07) !important;
}

.gradio-container .block:hover {
    border-color: rgba(0,242,254,0.24) !important;
    box-shadow: 0 18px 70px rgba(0,0,0,0.38), 0 0 28px rgba(0,242,254,0.08) !important;
}

.gradio-container .tab-nav {
    position: sticky !important;
    top: 66px !important;
    z-index: 30 !important;
    padding: 10px !important;
    background: rgba(5,8,22,0.76) !important;
    border: 1px solid rgba(255,255,255,0.10) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(18px) !important;
}

.gradio-container .tab-nav button {
    border-radius: 10px !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
}

.gradio-container .tab-nav button.selected {
    background: linear-gradient(135deg, rgba(0,242,254,0.18), rgba(127,0,255,0.18)) !important;
    border: 1px solid rgba(0,242,254,0.38) !important;
    box-shadow: 0 0 22px rgba(0,242,254,0.18) !important;
}

.gradio-container textarea,
.gradio-container input[type="text"] {
    background: rgba(5,8,22,0.86) !important;
    border: 1px solid rgba(0,242,254,0.16) !important;
}

.gradio-container button.primary-btn {
    position: relative !important;
    overflow: hidden !important;
    background: linear-gradient(135deg, var(--nm-cyan), var(--nm-blue) 52%, var(--nm-magenta)) !important;
    border-radius: 12px !important;
    box-shadow: 0 0 26px rgba(0,242,254,0.35), 0 12px 32px rgba(79,172,254,0.18) !important;
}

.gradio-container button.primary-btn::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent);
    transform: translateX(-120%);
    transition: transform 0.55s ease;
}

.gradio-container button.primary-btn:hover::after {
    transform: translateX(120%);
}

.p2-section-header {
    position: relative;
    overflow: hidden;
    background: linear-gradient(90deg, rgba(0,242,254,0.12), rgba(127,0,255,0.12), rgba(255,43,214,0.08)) !important;
    border: 1px solid rgba(0,242,254,0.18) !important;
    border-left: 4px solid var(--nm-cyan) !important;
    box-shadow: 0 0 24px rgba(0,242,254,0.08);
}

.article-card {
    border-radius: 14px !important;
    background: linear-gradient(135deg, rgba(15,23,42,0.78), rgba(11,16,32,0.58)) !important;
    border: 1px solid rgba(0,242,254,0.14) !important;
    box-shadow: 0 12px 34px rgba(0,0,0,0.22) !important;
}

.article-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255,43,214,0.26) !important;
    box-shadow: 0 16px 44px rgba(0,0,0,0.32), 0 0 28px rgba(255,43,214,0.12) !important;
}

@keyframes nm-grid-drift {
    from { background-position: 0 0; }
    to { background-position: 46px 46px; }
}

@keyframes nm-scan {
    from { transform: translateX(-8%); }
    to { transform: translateX(8%); }
}

@keyframes nm-type {
    from { width: 0; }
    to { width: 25ch; }
}

@keyframes nm-caret {
    50% { border-color: transparent; }
}

@keyframes nm-float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}

@keyframes nm-globe-spin {
    from { background-position: 0 0, 0 0, 0 0, 0 0; }
    to { background-position: 0 0, 0 0, 120px 0, 0 80px; }
}

@keyframes nm-orbit {
    to { transform: rotateZ(395deg); }
}

@keyframes nm-stream {
    0%, 100% { transform: scaleX(0.16); opacity: 0.35; }
    50% { transform: scaleX(1); opacity: 0.95; }
}

@keyframes nm-shimmer {
    0%, 45% { transform: translateX(-110%); }
    75%, 100% { transform: translateX(110%); }
}

@keyframes nm-ticker {
    from { transform: translateX(0); }
    to { transform: translateX(-50%); }
}

@media (max-width: 980px) {
    .nm-nav {
        align-items: flex-start;
        flex-direction: column;
    }

    .nm-hero {
        padding: 34px 22px 24px;
    }

    .nm-hero-inner {
        grid-template-columns: 1fr;
    }

    .nm-visual {
        min-height: 320px;
    }

    .nm-counter-grid {
        grid-template-columns: repeat(2, minmax(130px, 1fr));
    }
}

@media (max-width: 560px) {
    .nm-nav-links span {
        font-size: 11px;
        padding: 7px 8px;
    }

    .nm-hero h1 {
        font-size: 42px;
    }

    .nm-typewriter {
        white-space: normal;
        animation: none;
        width: auto;
        border-right: 0;
    }

    .nm-counter-grid {
        grid-template-columns: 1fr;
    }
}
"""
