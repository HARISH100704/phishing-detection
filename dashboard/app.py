import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import random

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Phishing Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

* { font-family: 'Inter', sans-serif; box-sizing: border-box; }
.main, .block-container { background: #0b0e1a !important; }
.block-container { padding: 1.2rem 2rem !important; max-width: 100% !important; }

/* Top nav bar */
.topbar {
    background: #0f1320;
    border-bottom: 1px solid #1e2640;
    padding: 0.7rem 1.5rem;
    display: flex;
    align-items: center;
    gap: 1.5rem;
    margin: -1.2rem -2rem 1.5rem -2rem;
}
.topbar-title {
    font-size: 1rem;
    font-weight: 600;
    color: #fff;
    background: #1a6be0;
    padding: 0.25rem 0.9rem;
    border-radius: 4px;
}
.topbar-tab {
    font-size: 0.85rem;
    color: #6b7fa3;
    cursor: pointer;
    padding: 0.25rem 0;
    border-bottom: 2px solid transparent;
}
.topbar-tab.active { color: #4a9eff; border-bottom-color: #4a9eff; }
.topbar-actions { margin-left: auto; display: flex; gap: 1rem; align-items: center; }
.topbar-btn {
    font-size: 0.8rem;
    color: #6b7fa3;
    background: none;
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 0.3rem;
}

/* Filter bar */
.filterbar {
    background: #0f1320;
    border: 1px solid #1e2640;
    border-radius: 8px;
    padding: 0.6rem 1rem;
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 1.2rem;
}
.filter-tag {
    background: #1a2540;
    border: 1px solid #2a3a60;
    border-radius: 4px;
    padding: 0.2rem 0.7rem;
    font-size: 0.78rem;
    color: #8ba3cc;
    font-family: 'JetBrains Mono', monospace;
}
.filter-label { font-size: 0.78rem; color: #4a6080; }

/* Metric cards */
.metric-row { display: flex; gap: 1rem; margin-bottom: 1.2rem; }
.metric-card {
    flex: 1;
    background: #0f1320;
    border: 1px solid #1e2640;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    cursor: pointer;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: #2a4a80; }
.metric-card.alert { border-left: 3px solid #ef4444; }
.metric-card.warn  { border-left: 3px solid #f59e0b; }
.metric-card.ok    { border-left: 3px solid #22c55e; }
.metric-card.info  { border-left: 3px solid #4a9eff; }
.metric-label { font-size: 0.72rem; color: #4a6080; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 0.4rem; }
.metric-value { font-size: 2.2rem; font-weight: 700; line-height: 1; }
.metric-value.red    { color: #ef4444; }
.metric-value.orange { color: #f59e0b; }
.metric-value.green  { color: #22c55e; }
.metric-value.blue   { color: #4a9eff; }
.metric-sub { font-size: 0.72rem; color: #4a6080; margin-top: 0.3rem; }

/* Chart cards */
.chart-card {
    background: #0f1320;
    border: 1px solid #1e2640;
    border-radius: 8px;
    padding: 1rem 1.2rem;
}
.chart-title {
    font-size: 0.78rem;
    font-weight: 600;
    color: #6b7fa3;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 0.8rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.chart-expand { color: #2a4a80; cursor: pointer; font-size: 1rem; }

/* Table */
.scan-table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.scan-table th {
    background: #0b0e1a;
    color: #4a6080;
    font-weight: 500;
    text-transform: uppercase;
    font-size: 0.7rem;
    letter-spacing: 0.8px;
    padding: 0.6rem 1rem;
    text-align: left;
    border-bottom: 1px solid #1e2640;
}
.scan-table td {
    padding: 0.7rem 1rem;
    border-bottom: 1px solid #131828;
    color: #c8d4e8;
    vertical-align: middle;
}
.scan-table tr:hover td { background: #111828; }
.badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}
.badge-phish { background: #2a0808; color: #ef4444; border: 1px solid #4a1010; }
.badge-safe  { background: #082008; color: #22c55e; border: 1px solid #104010; }
.badge-crit  { background: #2a0808; color: #ef4444; }
.badge-high  { background: #2a1508; color: #f59e0b; }
.badge-med   { background: #1a1a08; color: #eab308; }
.badge-low   { background: #082008; color: #22c55e; }
.url-cell { font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: #8ba3cc; max-width: 320px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* Input area */
.input-card {
    background: #0f1320;
    border: 1px solid #1e2640;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.2rem;
}
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #080c18 !important;
    border: 1px solid #1e2640 !important;
    border-radius: 6px !important;
    color: #c8d4e8 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #4a9eff !important;
    box-shadow: 0 0 0 2px rgba(74,158,255,0.15) !important;
}
.stButton > button {
    background: #1a6be0 !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.5rem 1.5rem !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
}
.stButton > button:hover { background: #2277ee !important; }

div[data-testid="stTabs"] { background: #0f1320; border-radius: 8px; padding: 0.5rem 0.5rem 0; }
div[data-testid="stTabs"] button { color: #6b7fa3 !important; font-size: 0.85rem !important; }
div[data-testid="stTabs"] button[aria-selected="true"] { color: #4a9eff !important; }

.result-phish { background: #130808; border: 1px solid #3a1010; border-radius: 8px; padding: 1rem 1.2rem; margin: 0.8rem 0; }
.result-safe  { background: #081308; border: 1px solid #103a10; border-radius: 8px; padding: 1rem 1.2rem; margin: 0.8rem 0; }
.verdict-text-phish { font-size: 1.5rem; font-weight: 700; color: #ef4444; }
.verdict-text-safe  { font-size: 1.5rem; font-weight: 700; color: #22c55e; }
</style>
""", unsafe_allow_html=True)

# ── Session state for scan history ──────────────────────────
if "scan_history" not in st.session_state:
    st.session_state.scan_history = []
if "stats" not in st.session_state:
    st.session_state.stats = {"total": 0, "phishing": 0, "safe": 0, "high_risk": 0}

# ── Top bar ──────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
    <span class="topbar-title">Threat Detection</span>
    <span class="topbar-tab active">Dashboard</span>
    <span class="topbar-tab">Events</span>
    <span class="topbar-tab">Reports</span>
    <div class="topbar-actions">
        <span style="color:#4a6080;font-size:0.8rem">Last 24 hours &nbsp;▼</span>
        <span style="background:#1a6be0;color:#fff;font-size:0.78rem;padding:0.25rem 0.8rem;border-radius:4px;cursor:pointer">Refresh</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Filter bar ───────────────────────────────────────────────
st.markdown("""
<div class="filterbar">
    <span class="filter-label">Active filters:</span>
    <span class="filter-tag">detection.engine: phishing-ml-v1</span>
    <span class="filter-tag">+ Add filter</span>
</div>
""", unsafe_allow_html=True)

# ── Metrics row ──────────────────────────────────────────────
s = st.session_state.stats
phish_rate = f"{(s['phishing']/s['total']*100):.0f}%" if s['total'] > 0 else "0%"

st.markdown(f"""
<div class="metric-row">
    <div class="metric-card info">
        <div class="metric-label">Total Scans</div>
        <div class="metric-value blue">{s['total']}</div>
        <div class="metric-sub">Last 24 hours</div>
    </div>
    <div class="metric-card alert">
        <div class="metric-label">Phishing Detected</div>
        <div class="metric-value red">{s['phishing']}</div>
        <div class="metric-sub">Detection rate: {phish_rate}</div>
    </div>
    <div class="metric-card ok">
        <div class="metric-label">Safe URLs</div>
        <div class="metric-value green">{s['safe']}</div>
        <div class="metric-sub">Cleared by ML model</div>
    </div>
    <div class="metric-card warn">
        <div class="metric-label">High Risk</div>
        <div class="metric-value orange">{s['high_risk']}</div>
        <div class="metric-sub">Score above 60</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Charts row ───────────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Scan Activity — Last 24 Hours <span class="chart-expand">⤢</span></div>', unsafe_allow_html=True)

    # Build timeline from history
    now = datetime.now()
    hours = [(now - timedelta(hours=i)).strftime("%H:00") for i in range(23, -1, -1)]
    phish_counts = [0] * 24
    safe_counts  = [0] * 24
    for scan in st.session_state.scan_history:
        idx = 23
        phish_counts[idx] += 1 if scan["label"] == "phishing" else 0
        safe_counts[idx]  += 1 if scan["label"] == "legitimate" else 0

    fig1 = go.Figure()
    fig1.add_trace(go.Bar(x=hours, y=phish_counts, name="Phishing", marker_color="#ef4444", opacity=0.85))
    fig1.add_trace(go.Bar(x=hours, y=safe_counts,  name="Safe",     marker_color="#22c55e", opacity=0.85))
    fig1.update_layout(
        barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=200,
        margin=dict(t=10, b=30, l=30, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(color="#6b7fa3", size=11)),
        xaxis=dict(tickfont=dict(color="#4a6080", size=10), gridcolor="#131828", tickangle=-45),
        yaxis=dict(tickfont=dict(color="#4a6080", size=10), gridcolor="#131828"),
        bargap=0.3
    )
    st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Top Threat Indicators <span class="chart-expand">⤢</span></div>', unsafe_allow_html=True)

    labels = ["Suspicious TLD", "IP-based URL", "Phishing Keyword", "No HTTPS", "Excessive Subdomains", "Redirect Chain"]
    counts = [0] * 6
    for scan in st.session_state.scan_history:
        if scan.get("features"):
            f = scan["features"]
            if f.get("suspicious_tld"):      counts[0] += 1
            if f.get("has_ip"):              counts[1] += 1
            if f.get("has_phishing_keyword"):counts[2] += 1
            if not f.get("has_https"):       counts[3] += 1
            if f.get("subdomain_count",0)>3: counts[4] += 1
            if f.get("has_redirect"):        counts[5] += 1

    colors = ["#ef4444","#f59e0b","#f97316","#eab308","#84cc16","#22c55e"]
    fig2 = go.Figure(go.Pie(
        labels=labels, values=[max(c,1) for c in counts],
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="#0b0e1a", width=2)),
        textinfo="none",
        hovertemplate="%{label}: %{value}<extra></extra>"
    ))
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=200,
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(font=dict(color="#6b7fa3", size=10), orientation="v", x=1.05)
    )
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# ── Scan Input ───────────────────────────────────────────────
st.markdown('<div class="chart-card" style="margin-top:1rem">', unsafe_allow_html=True)
tab1, tab2 = st.tabs(["URL Analysis", "Email Analysis"])

def _show_result(data, input_val):
    label = data.get("label", "unknown")
    score = data.get("threat_score", 0)
    risk  = (data.get("risk_level") or "low").upper()
    prob  = data.get("probability", 0)

    # Update stats
    st.session_state.stats["total"] += 1
    if label == "phishing":
        st.session_state.stats["phishing"] += 1
    else:
        st.session_state.stats["safe"] += 1
    if score > 60:
        st.session_state.stats["high_risk"] += 1

    # Add to history
    st.session_state.scan_history.append({
        "time": datetime.now().strftime("%H:%M:%S"),
        "input": input_val,
        "label": label,
        "score": score,
        "risk": risk,
        "features": data.get("features", {})
    })

    is_phish = label == "phishing"
    css  = "result-phish" if is_phish else "result-safe"
    vcss = "verdict-text-phish" if is_phish else "verdict-text-safe"
    icon = "PHISHING DETECTED" if is_phish else "SAFE"

    st.markdown(f"""
    <div class="{css}">
        <div class="{vcss}">{icon}</div>
        <div style="color:#6b7fa3;font-size:0.8rem;margin-top:0.3rem">
            Confidence: {prob*100:.1f}% &nbsp;|&nbsp; Risk Level: {risk} &nbsp;|&nbsp; Threat Score: {score}/100
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([1, 2])
    with c1:
        gauge_color = "#ef4444" if score > 60 else "#f59e0b" if score > 40 else "#22c55e"
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=score,
            domain={"x": [0,1], "y": [0,1]},
            number={"font": {"color": gauge_color, "size": 40, "family": "Inter"}, "suffix": "/100"},
            gauge={
                "axis": {"range": [0,100], "tickcolor": "#1e2640", "tickfont": {"color": "#1e2640"}},
                "bar":  {"color": gauge_color, "thickness": 0.2},
                "bgcolor": "#080c18",
                "borderwidth": 0,
                "steps": [
                    {"range": [0,40],  "color": "#081408"},
                    {"range": [40,60], "color": "#141408"},
                    {"range": [60,80], "color": "#140808"},
                    {"range": [80,100],"color": "#1a0505"},
                ],
            },
            title={"text": "Threat Score", "font": {"color": "#4a6080", "size": 12}}
        ))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          height=220, margin=dict(t=30, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        if "explanation" in data and data["explanation"]:
            st.markdown('<div style="color:#4a6080;font-size:0.7rem;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:0.5rem">Feature Signals</div>', unsafe_allow_html=True)
            for feat, val in data["explanation"].items():
                bar_w = min(int(abs(val) * 80), 100)
                bar_color = "#ef4444" if val > 0 else "#22c55e"
                direction = "raises risk" if val > 0 else "lowers risk"
                st.markdown(f"""
                <div style="background:#080c18;border-radius:6px;padding:0.5rem 0.8rem;margin:0.25rem 0;display:flex;align-items:center;gap:0.8rem">
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#6b7fa3;min-width:160px">{feat}</span>
                    <div style="flex:1;background:#131828;border-radius:3px;height:5px">
                        <div style="width:{bar_w}%;background:{bar_color};height:5px;border-radius:3px"></div>
                    </div>
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:{bar_color};min-width:120px">{val:+.3f} ({direction})</span>
                </div>
                """, unsafe_allow_html=True)

    with st.expander("Raw feature values"):
        st.json(data.get("features", {}))

with tab1:
    url_input    = st.text_input("Enter a URL", placeholder="https://example.com or http://paypal-verify.tk/login", label_visibility="collapsed")
    show_explain = st.checkbox("Show feature explanation", value=True)
    col_a, col_b = st.columns([1,4])
    with col_a:
        analyze = st.button("Analyze URL", use_container_width=True)
    with col_b:
        st.markdown('<span style="color:#2a4060;font-size:0.75rem;line-height:2.2">Try: http://paypal-verify.tk/login?account=suspended</span>', unsafe_allow_html=True)

    if analyze:
        if url_input:
            with st.spinner("Scanning..."):
                try:
                    r = requests.post(f"{API_URL}/analyze/url",
                                      json={"url": url_input, "explain": show_explain}, timeout=10)
                    _show_result(r.json(), url_input)
                    st.rerun()
                except Exception as e:
                    st.error(f"API not running. Start it with: python -m uvicorn src.api.main:app --reload")
        else:
            st.warning("Enter a URL.")

with tab2:
    email_input   = st.text_area("Paste email", height=120,
                                  placeholder="From: security@paypal-verify.tk\nSubject: URGENT: Your account is suspended!\n\nDear user, click here immediately...",
                                  label_visibility="collapsed")
    show_explain2 = st.checkbox("Show explanation", value=True, key="email_explain")
    if st.button("Analyze Email"):
        if email_input:
            with st.spinner("Scanning..."):
                try:
                    r = requests.post(f"{API_URL}/analyze/email",
                                      json={"raw_email": email_input, "explain": show_explain2}, timeout=10)
                    _show_result(r.json(), email_input[:60]+"...")
                    st.rerun()
                except Exception as e:
                    st.error(f"API not running. Start it with: python -m uvicorn src.api.main:app --reload")
        else:
            st.warning("Paste email content.")

st.markdown('</div>', unsafe_allow_html=True)

# ── Recent Scans Table ───────────────────────────────────────
if st.session_state.scan_history:
    st.markdown('<div class="chart-card" style="margin-top:1rem">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Recent Scans</div>', unsafe_allow_html=True)

    rows = ""
    for scan in reversed(st.session_state.scan_history[-20:]):
        badge_class = "badge-phish" if scan["label"] == "phishing" else "badge-safe"
        badge_text  = "PHISHING" if scan["label"] == "phishing" else "SAFE"
        risk = scan.get("risk","LOW")
        risk_class = f"badge-{risk.lower()}" if risk.lower() in ['crit','high','med','low'] else "badge-low"
        score_color = "#ef4444" if scan["score"] > 60 else "#f59e0b" if scan["score"] > 40 else "#22c55e"
        rows += f"""
        <tr>
            <td style="color:#4a6080">{scan['time']}</td>
            <td class="url-cell">{scan['input'][:60]}</td>
            <td><span class="badge {badge_class}">{badge_text}</span></td>
            <td style="color:{score_color};font-family:'JetBrains Mono',monospace;font-weight:600">{scan['score']}/100</td>
            <td><span class="badge {risk_class}">{risk}</span></td>
        </tr>
        """

    st.markdown(f"""
    <table class="scan-table">
        <thead>
            <tr>
                <th>Time</th>
                <th>URL / Email</th>
                <th>Classification</th>
                <th>Score</th>
                <th>Risk</th>
            </tr>
        </thead>
        <tbody>{rows}</tbody>
    </table>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
