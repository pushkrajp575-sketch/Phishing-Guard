import os
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="PhishGuard AI — URL Security Scanner",
    page_icon="🛡️",
    layout="wide",
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

if "history" not in st.session_state:
    st.session_state.history = []

# ── Windows 10/11 Fluent Reveal Spotlight + Liquid Glass CSS ─────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Animated flagship dark background */
    .stApp {
        background: #060911;
        overflow-x: hidden;
    }
    .stApp::before, .stApp::after {
        content: "";
        position: fixed;
        border-radius: 50%;
        filter: blur(110px);
        opacity: 0.42;
        z-index: 0;
        pointer-events: none;
        animation: orbDrift 16s ease-in-out infinite alternate;
    }
    .stApp::before {
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, #2563eb 0%, #1e40af 45%, transparent 72%);
        top: -120px;
        left: -100px;
    }
    .stApp::after {
        width: 460px;
        height: 460px;
        background: radial-gradient(circle, #f59e0b 0%, #b45309 38%, transparent 72%);
        bottom: -140px;
        right: -90px;
        animation-delay: -8s;
    }
    @keyframes orbDrift {
        0%   { transform: translate(0, 0) scale(1); }
        100% { transform: translate(60px, 40px) scale(1.12); }
    }

    #MainMenu, footer, header { visibility: hidden; }

    /* Broad centered dashboard container */
    .block-container {
        position: relative;
        z-index: 1;
        max-width: 1120px;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }

    /* Glass Reveal Card (Windows 10 Fluent spotlight via CSS vars) */
    .glass-card {
        position: relative;
        overflow: hidden;
        background: rgba(255, 255, 255, 0.055);
        backdrop-filter: blur(26px) saturate(180%);
        -webkit-backdrop-filter: blur(26px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 22px;
        padding: 1.45rem 1.6rem;
        margin-bottom: 1rem;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.2);
        transition: border-color 0.25s ease, transform 0.2s ease;
    }
    .glass-card::before {
        content: "";
        position: absolute;
        inset: 0;
        pointer-events: none;
        background: radial-gradient(
            380px circle at var(--mouse-x, -500px) var(--mouse-y, -500px),
            rgba(255, 255, 255, 0.14),
            rgba(59, 130, 246, 0.06) 35%,
            transparent 70%
        );
        opacity: 0;
        transition: opacity 0.25s ease;
    }
    .glass-card:hover::before {
        opacity: 1;
    }
    .glass-card:hover {
        border-color: rgba(255, 255, 255, 0.28);
    }

    /* Header */
    .hero-badge {
        display: inline-block;
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: #93c5fd;
        background: rgba(59, 130, 246, 0.14);
        border: 1px solid rgba(147, 197, 253, 0.28);
        margin-bottom: 0.65rem;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: #f8fafc;
        margin: 0;
        line-height: 1.15;
    }
    .hero-sub {
        font-size: 0.96rem;
        color: rgba(226, 232, 240, 0.7);
        margin: 0.35rem 0 0 0;
    }

    /* Top KPI stat cards */
    .stat-label {
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: rgba(203, 213, 225, 0.65);
        font-weight: 600;
    }
    .stat-value {
        font-size: 1.45rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 0.25rem;
    }

    /* Pill inputs & buttons */
    [data-testid="stForm"] {
        border: none !important;
        padding: 0 !important;
        background: transparent !important;
    }
    [data-testid="stTextInput"] input {
        border-radius: 999px !important;
        padding: 0.85rem 1.35rem !important;
        background: rgba(15, 23, 42, 0.62) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        color: #f8fafc !important;
        font-size: 0.95rem !important;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #60a5fa !important;
        box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.25) !important;
    }
    [data-testid="stFormSubmitButton"] button {
        width: 100%;
        border-radius: 999px !important;
        padding: 0.78rem 1.5rem !important;
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 55%, #1d4ed8 100%) !important;
        color: #fff !important;
        font-weight: 600 !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        box-shadow: 0 10px 25px rgba(37, 99, 235, 0.35);
        transition: all 0.2s ease;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-2px);
        box-shadow: 0 14px 30px rgba(59, 130, 246, 0.5);
    }

    /* Result badge & animated gauge */
    .status-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.8rem;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .badge-safe {
        color: #4ade80;
        background: rgba(34, 197, 94, 0.14);
        border: 1px solid rgba(74, 222, 128, 0.35);
    }
    .badge-danger {
        color: #f87171;
        background: rgba(239, 68, 68, 0.16);
        border: 1px solid rgba(248, 113, 113, 0.38);
    }
    .risk-percent {
        font-size: 1.9rem;
        font-weight: 800;
        color: #f8fafc;
        letter-spacing: -0.02em;
    }
    .gauge-track {
        width: 100%;
        height: 11px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.1);
        overflow: hidden;
    }
    .gauge-fill {
        height: 100%;
        border-radius: 999px;
        transition: width 0.6s ease;
    }
    .fill-safe { background: linear-gradient(90deg, #22c55e, #4ade80); }
    .fill-danger { background: linear-gradient(90deg, #f59e0b, #ef4444); }

    /* Feature mini tiles */
    .feat-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 0.65rem;
        margin-top: 1rem;
    }
    .feat-tile {
        background: rgba(15, 23, 42, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px;
        padding: 0.7rem 0.85rem;
    }
    .feat-name {
        font-size: 0.7rem;
        color: rgba(203, 213, 225, 0.65);
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .feat-val {
        font-size: 1.05rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 0.15rem;
    }

    /* History pill rows */
    .hist-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.6rem 0.85rem;
        border-radius: 12px;
        background: rgba(15, 23, 42, 0.48);
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 0.5rem;
        font-size: 0.82rem;
        color: #e2e8f0;
    }
    .hist-url {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 68%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Windows 10 Fluent Mouse Spotlight Tracker (JS) ────────────────────────────
components.html(
    """
    <script>
    const doc = window.parent.document;
    doc.addEventListener('mousemove', (e) => {
        const cards = doc.querySelectorAll('.glass-card');
        cards.forEach(card => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            card.style.setProperty('--mouse-x', `${x}px`); card.style.setProperty('--mouse-y', `${y}px`);
        });
    });
    </script>
    """,
    height=0,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="glass-card" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
      <div>
        <div class="hero-badge">Real-Time URL Shield</div>
        <h1 class="hero-title">PhishGuard AI</h1>
        <p class="hero-sub">Inspect any URL in real time using lexical security analysis & Random Forest inference.</p>
      </div>
      <div style="text-align:right;">
        <span style="padding:7px 14px; border-radius:999px; font-size:0.78rem; font-weight:600; color:#4ade80; background:rgba(34,197,94,0.12); border:1px solid rgba(74,222,128,0.3);">
          ● API Connected
        </span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Top Stats Row ─────────────────────────────────────────────────────────────
total_scans = len(st.session_state.history)
phish_count = sum(1 for h in st.session_state.history if h["prediction"] == "Phishing")
safe_count = total_scans - phish_count

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="glass-card"><div class="stat-label">Total Scans</div><div class="stat-value">{total_scans}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="glass-card"><div class="stat-label">Safe URLs</div><div class="stat-value" style="color:#4ade80;">{safe_count}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="glass-card"><div class="stat-label">Flagged Threats</div><div class="stat-value" style="color:#f87171;">{phish_count}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown('<div class="glass-card"><div class="stat-label">Features Checked</div><div class="stat-value">9</div></div>', unsafe_allow_html=True)

# ── Main 2-Column Dashboard ───────────────────────────────────────────────────
left, right = st.columns([1.35, 1])

with left:
    st.markdown("#### 🔍 Scan a Website URL")
    with st.form("scan_form"):
        url = st.text_input(
            "Enter URL",
            placeholder="https://www.abc.com",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Scan URL")

    if submitted:
        if not url.strip():
            st.warning("Please enter a URL first.")
        else:
            with st.spinner("Analyzing lexical security signals..."):
                try:
                    res = requests.post(
                        f"{API_URL}/predict",
                        json={"url": url.strip()},
                        timeout=20,
                    )
                    res.raise_for_status()
                    data = res.json()
                    st.session_state.last_result = data
                    st.session_state.history.insert(0, {
                        "url": data["url"],
                        "prediction": data["prediction"],
                        "prob": data["phishing_probability"],
                    })
                    st.session_state.history = st.session_state.history[:6]
                except requests.RequestException:
                    st.error("Could not connect to the FastAPI backend on port 8000.")

    # Results card
    if "last_result" in st.session_state:
        data = st.session_state.last_result
        prob = float(data["phishing_probability"])
        is_phish = data["prediction"] == "Phishing"
        badge_cls = "badge-danger" if is_phish else "badge-safe"
        fill_cls = "fill-danger" if is_phish else "fill-safe"
        badge_txt = "🚨 Phishing Detected" if is_phish else "✅ Looks Legitimate"

        feats = data["features"]
        tiles_html = "".join(
            f'<div class="feat-tile"><div class="feat-name">{k.replace("_", " ")}</div><div class="feat-val">{v}</div></div>'
            for k, v in feats.items()
        )

        st.markdown(
            f"""
            <div class="glass-card">
              <div class="status-row">
                <span class="status-badge {badge_cls}">{badge_txt}</span>
                <span class="risk-percent">{prob:.1f}%</span>
              </div>
              <div class="gauge-track">
                <div class="gauge-fill {fill_cls}" style="width:{min(max(prob, 2), 100)}%;"></div>
              </div>
              <div style="margin-top:0.55rem; font-size:0.8rem; color:rgba(226,232,240,0.65);">
                Scanned: <code>{data["url"]}</code>
              </div>
              <div class="feat-grid">{tiles_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with right:
    st.markdown(
        """
        <div class="glass-card">
          <div class="stat-label" style="margin-bottom:0.6rem;">What We Check</div>
          <div style="font-size:0.85rem; color:rgba(226,232,240,0.78); line-height:1.7;">
            • <b>HTTPS Protocol</b> — Checks encrypted transport<br>
            • <b>IP Address Host</b> — Flags raw numeric IPs<br>
            • <b>Suspicious Keywords</b> — Detects login, verify, bank, etc.<br>
            • <b>URL Structure</b> — Length, dots, subdirs & query params<br>
            • <b>Obfuscation Signals</b> — Digits & special symbols (@, -, _, %)
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.history:
        rows = ""
        for item in st.session_state.history:
            color = "#f87171" if item["prediction"] == "Phishing" else "#4ade80"
            rows += (
                f'<div class="hist-item">'
                f'<span class="hist-url">{item["url"]}</span>'
                f'<span style="color:{color}; font-weight:600;">{item["prob"]:.0f}%</span>'
                f'</div>'
            )
        st.markdown(
            f'<div class="glass-card"><div class="stat-label" style="margin-bottom:0.7rem;">Recent Scans</div>{rows}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="glass-card"><div class="stat-label" style="margin-bottom:0.4rem;">Recent Scans</div><div style="font-size:0.84rem; color:rgba(226,232,240,0.55);">No URLs scanned yet. Test a link on the left to see history here.</div></div>',
            unsafe_allow_html=True,
        )
