import time
from collections import Counter, defaultdict

import plotly.graph_objects as go
import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_TIMEOUT = 600

st.set_page_config(
    page_title="FinIntel OS — Agentic GenAI Financial Intelligence Platform",
    page_icon="🏦",
    layout="wide",
)

# -----------------------------
# Premium CSS
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background:
            linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px),
            radial-gradient(circle at 15% 20%, rgba(59,130,246,0.10), transparent 30%),
            radial-gradient(circle at 85% 15%, rgba(168,85,247,0.10), transparent 25%),
            radial-gradient(circle at 50% 85%, rgba(34,197,94,0.06), transparent 25%),
            linear-gradient(180deg, #050816 0%, #030712 45%, #02040b 100%);
        background-size: 40px 40px, 40px 40px, auto, auto, auto, auto;
        color: #F8FAFC;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15,23,42,0.98), rgba(2,6,23,0.98));
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    .block-container {
        padding-top: 5.2rem;
        padding-bottom: 2rem;
        max-width: 1520px;
    }

    .top-status-bar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 999;
        backdrop-filter: blur(14px);
        background: rgba(2,6,23,0.78);
        border-bottom: 1px solid rgba(255,255,255,0.08);
        padding: 10px 22px;
    }

    .top-status-inner {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
        color: #E2E8F0;
        font-size: 0.9rem;
        font-weight: 600;
    }

    .top-pill, .system-pill {
        display:inline-block;
        padding:7px 12px;
        border-radius:999px;
        margin-right:8px;
        margin-bottom:8px;
        font-size:0.82rem;
        font-weight:700;
        border:1px solid rgba(255,255,255,0.08);
        background: rgba(15,23,42,0.74);
        color:#CBD5E1;
    }

    .hero-shell {
        position: relative;
        border-radius: 26px;
        padding: 1px;
        background: linear-gradient(
            120deg,
            rgba(59,130,246,0.65),
            rgba(168,85,247,0.65),
            rgba(16,185,129,0.55),
            rgba(59,130,246,0.65)
        );
        background-size: 200% 200%;
        animation: borderFlow 8s linear infinite;
        box-shadow: 0 0 40px rgba(59,130,246,0.12);
        margin-bottom: 18px;
    }

    .hero-card {
        border-radius: 25px;
        padding: 28px 30px;
        background: linear-gradient(135deg, rgba(15,23,42,0.92), rgba(17,24,39,0.78));
        backdrop-filter: blur(14px);
        box-shadow: 0 20px 60px rgba(0,0,0,0.35);
    }

    @keyframes borderFlow {
        0% { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
    }

    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 14px;
        border-radius: 999px;
        background: rgba(15,23,42,0.78);
        border: 1px solid rgba(255,255,255,0.08);
        color: #E2E8F0;
        font-size: 0.88rem;
        font-weight: 600;
    }

    .live-dot {
        width: 10px;
        height: 10px;
        border-radius: 999px;
        background: #22c55e;
        box-shadow: 0 0 12px #22c55e;
        animation: pulse 1.4s infinite;
    }

    @keyframes pulse {
        0% { transform: scale(0.95); opacity: 0.9; }
        50% { transform: scale(1.25); opacity: 1; }
        100% { transform: scale(0.95); opacity: 0.9; }
    }

    .glass-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 18px 20px;
        box-shadow: 0 12px 40px rgba(0,0,0,0.28);
        backdrop-filter: blur(10px);
    }

    .metric-card {
        background: linear-gradient(180deg, rgba(15,23,42,0.88), rgba(17,24,39,0.78));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 16px 18px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.25);
        min-height: 110px;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        transition: 0.2s ease;
        box-shadow: 0 14px 36px rgba(0,0,0,0.32);
    }

    .tiny-label {
        color: #94A3B8;
        font-size: 0.82rem;
        margin-bottom: 4px;
    }

    .big-value {
        font-size: 2rem;
        font-weight: 700;
        color: #F8FAFC;
    }

    .section-title {
        font-size: 1.9rem;
        font-weight: 800;
        margin-bottom: 0.3rem;
        color: #F8FAFC;
    }

    .section-subtitle {
        color: #94A3B8;
        font-size: 0.98rem;
        margin-bottom: 1rem;
    }

    .status-badge {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
        border: 1px solid rgba(255,255,255,0.10);
    }

    .badge-green { background: rgba(34,197,94,0.16); color: #86EFAC; }
    .badge-yellow { background: rgba(234,179,8,0.16); color: #FDE68A; }
    .badge-red { background: rgba(239,68,68,0.16); color: #FCA5A5; }
    .badge-blue { background: rgba(59,130,246,0.16); color: #93C5FD; }
    .badge-purple { background: rgba(168,85,247,0.16); color: #D8B4FE; }

    .packet-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 999px;
        background: rgba(59,130,246,0.14);
        color: #93C5FD;
        border: 1px solid rgba(147,197,253,0.18);
        font-size: 0.82rem;
        font-weight: 600;
    }

    .agent-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 999px;
        background: rgba(16,185,129,0.14);
        color: #6EE7B7;
        border: 1px solid rgba(110,231,183,0.18);
        font-size: 0.82rem;
        font-weight: 600;
        margin-right: 8px;
        margin-bottom: 8px;
    }

    .risk-high { color: #FCA5A5; font-weight: 700; }
    .risk-medium { color: #FDE68A; font-weight: 700; }
    .risk-low { color: #86EFAC; font-weight: 700; }

    .timeline-item {
        background: rgba(15,23,42,0.72);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 16px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }

    .report-box {
        background: linear-gradient(180deg, rgba(15,23,42,0.72), rgba(17,24,39,0.65));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 12px 40px rgba(0,0,0,0.28);
    }

    .legend-box {
        background: rgba(15,23,42,0.68);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 14px 16px;
        margin-top: 12px;
    }

    .phase-strip {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        margin: 10px 0 18px 0;
    }

    .phase-pill {
        padding: 10px 14px;
        border-radius: 14px;
        font-size: 0.88rem;
        font-weight: 700;
        border: 1px solid rgba(255,255,255,0.08);
        background: rgba(15,23,42,0.75);
        color: #CBD5E1;
    }

    .phase-done {
        background: rgba(34,197,94,0.14);
        color: #86EFAC;
        border: 1px solid rgba(134,239,172,0.18);
    }

    .alert-banner {
        background: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(251, 191, 36, 0.18);
        color: #FDE68A;
        border-radius: 16px;
        padding: 14px 16px;
        margin: 12px 0 18px 0;
        font-weight: 600;
    }

    .quick-chip {
        display: inline-block;
        padding: 8px 12px;
        border-radius: 999px;
        background: rgba(15,23,42,0.75);
        border: 1px solid rgba(255,255,255,0.08);
        margin-right: 8px;
        margin-bottom: 8px;
        color: #CBD5E1;
        font-size: 0.85rem;
    }

    div[data-testid="stTextArea"] textarea {
        border-radius: 18px !important;
        background: rgba(15,23,42,0.78) !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
    }

    div[data-testid="stButton"] button {
        border-radius: 14px !important;
        font-weight: 600 !important;
        padding: 0.65rem 1rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Session State
# -----------------------------
if "last_run" not in st.session_state:
    st.session_state.last_run = None
if "last_runtime" not in st.session_state:
    st.session_state.last_runtime = None
if "query_text" not in st.session_state:
    st.session_state.query_text = ""
if "pending_query_text" not in st.session_state:
    st.session_state.pending_query_text = None
if "presentation_mode" not in st.session_state:
    st.session_state.presentation_mode = False
if "technical_mode" not in st.session_state:
    st.session_state.technical_mode = True
if "viva_mode" not in st.session_state:
    st.session_state.viva_mode = False
if "selected_packet_id" not in st.session_state:
    st.session_state.selected_packet_id = "All"
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "backend_status" not in st.session_state:
    st.session_state.backend_status = "unknown"
if "backend_metrics" not in st.session_state:
    st.session_state.backend_metrics = {}

DEMO_QUERIES = [
    "How will AI adoption affect banking stocks, fintech lenders, and public market valuations over the next 5 years?",
    "What are the implications of rising interest rates on fintech lending startups and digital payment firms?",
    "How could tighter AI regulation affect banks, credit underwriting, and investor sentiment?",
]

# -----------------------------
# Helpers
# -----------------------------
def run_pipeline(query: str) -> dict:
    start = time.time()
    response = requests.post(
        f"{API_URL}/run",
        json={"query": query},
        timeout=API_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    st.session_state.last_runtime = round(time.time() - start, 2)
    if payload.get("status") != "success":
        raise Exception(payload.get("error", "Backend pipeline failed"))
    return payload["data"]

def get_backend_health() -> dict:
    try:
        response = requests.get(f"{API_URL}/health", timeout=10)
        response.raise_for_status()
        payload = response.json()
        st.session_state.backend_status = payload.get("status", "unknown")
        return payload
    except Exception:
        st.session_state.backend_status = "offline"
        return {"status": "offline"}

def get_backend_analytics() -> dict:
    try:
        response = requests.get(f"{API_URL}/analytics", timeout=10)
        response.raise_for_status()
        payload = response.json()
        if payload.get("status") == "success":
            st.session_state.backend_metrics = payload.get("metrics", {})
            return st.session_state.backend_metrics
        return {}
    except Exception:
        return {}

def get_recent_memory(limit: int = 5) -> list:
    try:
        response = requests.get(
            f"{API_URL}/memory",
            params={"limit": limit},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("status") == "success":
            return payload.get("memory", [])
        return []
    except Exception:
        return []

def get_confidence_badge(confidence: str) -> str:
    c = str(confidence).lower()
    if c == "high":
        return '<span class="status-badge badge-green">Confidence: High</span>'
    if c == "medium":
        return '<span class="status-badge badge-yellow">Confidence: Medium</span>'
    return '<span class="status-badge badge-red">Confidence: Low</span>'

def get_status_badge(status: str) -> str:
    s = str(status).lower()
    if s == "success":
        return '<span class="status-badge badge-green">Success</span>'
    if s == "failed":
        return '<span class="status-badge badge-red">Failed</span>'
    if s == "skipped":
        return '<span class="status-badge badge-yellow">Skipped</span>'
    return '<span class="status-badge badge-blue">Unknown</span>'

def count_agent_calls(results: list) -> int:
    return sum(len(result.get("outputs", [])) for result in results)

def count_successful_calls(results: list) -> int:
    return sum(
        1
        for result in results
        for output in result.get("outputs", [])
        if output.get("status") == "success"
    )

def count_failed_calls(results: list) -> int:
    return sum(
        1
        for result in results
        for output in result.get("outputs", [])
        if output.get("status") == "failed"
    )

def fallback_used(results: list) -> bool:
    return any(result.get("fallback_used", False) for result in results)

def average_latency(results: list) -> float:
    latencies = []
    for result in results:
        for output in result.get("outputs", []):
            latency = output.get("latency")
            if latency is not None:
                latencies.append(latency)
    return round(sum(latencies) / len(latencies), 2) if latencies else 0.0

def derive_risk_level(final_answer: str) -> str:
    text = (final_answer or "").lower()
    if any(word in text for word in ["high risk", "severe", "critical", "major uncertainty"]):
        return "High"
    if any(word in text for word in ["risk", "uncertainty", "volatility", "caution"]):
        return "Medium"
    return "Low"

def parse_report_sections(text: str) -> dict:
    sections = {
        "Executive Summary": "",
        "Key Drivers": "",
        "Risks / Uncertainties": "",
        "Confidence": "",
    }
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        for key in sections.keys():
            if line.lower().startswith(key.lower() + ":"):
                current = key
                value = line.split(":", 1)[1].strip()
                if value:
                    sections[key] += value + "\n"
                break
        else:
            if current:
                sections[current] += line + "\n"
    return {k: v.strip() for k, v in sections.items()}

def group_logs(logs: list) -> dict:
    grouped = defaultdict(list)
    for log in logs:
        if log.startswith("[Packetizer]"):
            grouped["Packetization"].append(log)
        elif log.startswith("[Execution]") or log.startswith("[Agent]"):
            grouped["Execution"].append(log)
        elif log.startswith("[Consensus]"):
            grouped["Consensus"].append(log)
        elif log.startswith("[Memory]"):
            grouped["Memory"].append(log)
        else:
            grouped["Other"].append(log)
    return grouped

def confidence_to_numeric(confidence: str) -> int:
    c = str(confidence).lower()
    if c == "high":
        return 85
    if c == "medium":
        return 60
    return 30

def get_packet_type_color(packet_type: str) -> str:
    mapping = {
        "market": "#60A5FA",
        "financial": "#34D399",
        "forecast": "#A78BFA",
        "risk": "#F87171",
        "regulatory": "#FBBF24",
        "general": "#94A3B8",
    }
    return mapping.get(str(packet_type).lower(), "#94A3B8")

def get_packet_type_badge(packet_type: str) -> str:
    color = get_packet_type_color(packet_type)
    return f'''
    <span style="
        display:inline-block;
        padding:5px 10px;
        border-radius:999px;
        background:{color}22;
        color:{color};
        border:1px solid {color}44;
        font-size:0.82rem;
        font-weight:600;
    ">{packet_type}</span>
    '''

def get_agent_contributions(results: list) -> dict:
    counter = Counter()
    for result in results:
        for output in result.get("outputs", []):
            counter[output.get("agent", "unknown_agent")] += 1
    return dict(counter)

def get_phase_completion(run_data: dict) -> dict:
    return {
        "Packetizer": bool(run_data.get("packets")),
        "Routing": bool(run_data.get("results")),
        "Agents": count_agent_calls(run_data.get("results", [])) > 0,
        "Consensus": bool(run_data.get("final_answer")),
        "Memory": run_data.get("status") == "success",
    }

def get_agent_status_summary(results: list) -> dict:
    summary = defaultdict(lambda: {"success": 0, "failed": 0})
    for result in results:
        for output in result.get("outputs", []):
            agent = output.get("agent", "unknown_agent")
            status = output.get("status", "unknown")
            if status == "success":
                summary[agent]["success"] += 1
            elif status == "failed":
                summary[agent]["failed"] += 1
    return dict(summary)

def filter_results_by_packet(results: list, packet_filter: str) -> list:
    if packet_filter == "All":
        return results
    try:
        packet_id = int(packet_filter)
        return [r for r in results if r.get("packet_id") == packet_id]
    except Exception:
        return results

# -----------------------------
# Sidebar
# -----------------------------
def render_sidebar() -> None:
    health = get_backend_health()
    metrics = get_backend_analytics()

    st.sidebar.markdown("## ⚙️ Control Panel")
    if health.get("status") == "healthy":
        st.sidebar.success("🟢 Backend Live")
    else:
        st.sidebar.error("🔴 Backend Offline")

    if metrics:
        st.sidebar.markdown("### 📈 Backend Metrics")
        st.sidebar.caption(f"Runs: {metrics.get('total_runs', 0)}")
        st.sidebar.caption(f"Avg Runtime: {metrics.get('avg_runtime_sec', 0)}s")
        st.sidebar.caption(f"Failures: {metrics.get('failed_runs', 0)}")
    st.sidebar.markdown(
        """
**System Profile**  
• Domain: Fintech / Financial Intelligence  
• Orchestration: LangGraph  
• Inference: Ollama  
• Mode: Multi-Agent Reasoning
        """
    )

    st.sidebar.markdown("### 🎛️ View Mode")
    st.session_state.presentation_mode = st.sidebar.toggle("Presentation Mode", value=st.session_state.presentation_mode)
    st.session_state.technical_mode = st.sidebar.toggle("Technical Mode", value=st.session_state.technical_mode)
    st.session_state.viva_mode = st.sidebar.toggle("Viva Mode", value=st.session_state.viva_mode)

    st.sidebar.markdown("### 🧠 Recent Queries")
    recent_items = get_recent_memory(limit=5)
    if recent_items:
        for item in reversed(recent_items):
            st.sidebar.markdown(f"**Query:** {item.get('query', 'Unknown query')}")
            st.sidebar.caption(f"Timestamp: {item.get('timestamp', 'Unknown time')}")
            st.sidebar.divider()
    else:
        st.sidebar.info("No memory found yet.")

    st.sidebar.markdown("### 📌 Suggested Demo Queries")
    for item in DEMO_QUERIES:
        st.sidebar.caption(f"• {item}")

# -----------------------------
# Header and top bar
# -----------------------------
def render_top_status_bar() -> None:
    runtime = st.session_state.last_runtime if st.session_state.last_runtime is not None else "—"
    st.markdown(
        f"""
        <div class="top-status-bar">
            <div class="top-status-inner">
                <div>
                    <span class="top-pill">LLM: Ollama</span>
                    <span class="top-pill">Backend: FastAPI</span>
                    <span class="top-pill">Workflow: LangGraph</span>
                    <span class="top-pill">Memory: Active</span>
                    <span class="top-pill">RAG: Ready</span>
                </div>
                <div>
                    <span class="top-pill">Runtime: {runtime}s</span>
                    <span class="top-pill">System: Live</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_header() -> None:
    st.markdown(
        """
        <div class="hero-shell">
            <div class="hero-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap;">
                    <div>
                        <div style="font-size:3rem; font-weight:800; line-height:1.1; color:#F8FAFC;">
                            🏦 FinIntel OS
                        </div>
                        <div style="margin-top:8px; color:#E2E8F0; font-size:1.15rem; font-weight:700;">
                            Agentic GenAI Financial Intelligence Platform
                        </div>
                        <div style="margin-top:10px; color:#94A3B8; font-size:1.02rem;">
                            Multi-Agent Market Research • Financial Analysis • Forecasting • Risk Intelligence
                        </div>
                        <div style="margin-top:14px;">
                            <span class="system-pill">LLM Online</span>
                            <span class="system-pill">Routing Active</span>
                            <span class="system-pill">Memory Synced</span>
                            <span class="system-pill">Fallback Ready</span>
                            <span class="system-pill">Retrieval Standby</span>
                        </div>
                    </div>
                    <div class="live-pill">
                        <span class="live-dot"></span>
                        SYSTEM LIVE
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------
# Demo chips and presets
# -----------------------------
def render_quick_queries() -> None:
    with st.expander("⚡ Quick Demo Queries", expanded=False):
        st.markdown(
            "".join([f'<span class="quick-chip">{q}</span>' for q in DEMO_QUERIES]),
            unsafe_allow_html=True,
        )
        cols = st.columns(len(DEMO_QUERIES))
        for idx, q in enumerate(DEMO_QUERIES):
            if cols[idx].button(f"Load Demo {idx+1}", key=f"demo_{idx}", use_container_width=True):
                st.session_state.pending_query_text = q
                st.rerun()

# -----------------------------
# Metrics and banners
# -----------------------------
def render_top_metrics(run_data: dict) -> None:
    packets = run_data.get("packets", [])
    results = run_data.get("results", [])
    confidence = run_data.get("confidence", "Low")

    total_calls = count_agent_calls(results)
    success_calls = count_successful_calls(results)
    failed_calls = count_failed_calls(results)
    avg_latency = average_latency(results)
    fallback_flag = "Yes" if fallback_used(results) else "No"

    cols = st.columns(6)
    metrics = [
        ("Packets", len(packets)),
        ("Agent Calls", total_calls),
        ("Successful", success_calls),
        ("Failed", failed_calls),
        ("Avg Latency", f"{avg_latency}s"),
        ("Fallback Used", fallback_flag),
    ]

    for col, (label, value) in zip(cols, metrics):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="tiny-label">{label}</div>
                    <div class="big-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    risk_level = derive_risk_level(run_data.get("final_answer", ""))
    risk_class = {"High": "risk-high", "Medium": "risk-medium", "Low": "risk-low"}[risk_level]

    st.markdown(
        f"""
        <div style="margin-top:14px; margin-bottom:10px;">
            {get_confidence_badge(confidence)}
            <span class="status-badge badge-blue">Runtime: {st.session_state.last_runtime}s</span>
            <span class="status-badge badge-purple">Risk: <span class="{risk_class}">{risk_level}</span></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_phase_strip(run_data: dict) -> None:
    phases = get_phase_completion(run_data)
    html = '<div class="phase-strip">'
    for phase, done in phases.items():
        cls = "phase-pill phase-done" if done else "phase-pill"
        prefix = "✓ " if done else "• "
        html += f'<div class="{cls}">{prefix}{phase}</div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

def render_fallback_banner(results: list) -> None:
    if fallback_used(results):
        st.markdown(
            '<div class="alert-banner">⚠️ Fallback routing was triggered during this run. Some outputs were recovered through backup agent execution.</div>',
            unsafe_allow_html=True,
        )

# -----------------------------
# Tabs
# -----------------------------
def render_summary_tab(run_data: dict) -> None:
    query = run_data.get("query", "")
    final_answer = run_data.get("final_answer", "")
    confidence = run_data.get("confidence", "Low")
    results = run_data.get("results", [])

    st.markdown('<div class="section-title">📊 Executive Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">High-level system output and operating signals.</div>', unsafe_allow_html=True)

    left, right = st.columns([1.7, 1])

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Query")
        st.info(query if query else "No query available")
        st.markdown("### Executive Summary")
        report = parse_report_sections(final_answer)
        summary = report.get("Executive Summary") or final_answer
        st.markdown(summary)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### System Signals")
        st.markdown(get_confidence_badge(confidence), unsafe_allow_html=True)
        st.markdown(get_status_badge(run_data.get("status", "unknown")), unsafe_allow_html=True)
        st.markdown(f"**Fallback Triggered:** {'Yes' if fallback_used(results) else 'No'}")
        st.markdown(f"**Agent Calls:** {count_agent_calls(results)}")
        st.markdown(f"**Successful Calls:** {count_successful_calls(results)}")
        st.markdown(f"**Failed Calls:** {count_failed_calls(results)}")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### Intelligence Quality Panel")
    g1, g2 = st.columns([1, 1.2])

    with g1:
        confidence_score = confidence_to_numeric(confidence)
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=confidence_score,
            title={"text": "Confidence Gauge"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "white"},
                "steps": [
                    {"range": [0, 40], "color": "#7f1d1d"},
                    {"range": [40, 70], "color": "#78350f"},
                    {"range": [70, 100], "color": "#14532d"},
                ],
            },
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font={"color": "white"},
            margin=dict(l=20, r=20, t=50, b=20),
            height=300,
        )
        st.plotly_chart(fig, use_container_width=True)

    with g2:
        st.markdown("#### Agent Contribution")
        contributions = get_agent_contributions(results)
        if contributions:
            total = sum(contributions.values())
            for agent, count in contributions.items():
                pct = round((count / total) * 100)
                st.markdown(f"**{agent}** — {count} calls ({pct}%)")
                st.progress(min(max(pct / 100, 0.0), 1.0))
        else:
            st.info("No agent contribution data available.")

        st.markdown("#### Recommendation Engine")
        risk_level = derive_risk_level(final_answer)
        if risk_level == "High":
            st.warning("Recommended Action: Review risk factors carefully before drawing strategic conclusions.")
        elif risk_level == "Medium":
            st.info("Recommended Action: Proceed with caution and validate assumptions with supporting evidence.")
        else:
            st.success("Recommended Action: Signals appear stable enough for exploratory decision-making.")

def render_packets_tab(packets: list, results: list) -> None:
    st.markdown('<div class="section-title">📦 Packet Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Cognitive decomposition of the query into financial reasoning packets.</div>', unsafe_allow_html=True)

    if not packets:
        st.warning("No packets generated.")
        return

    result_lookup = {r.get("packet_id"): r for r in results}

    selector_options = ["All"] + [str(packet.get("id", "unknown")) for packet in packets]
    selected = st.selectbox("Packet Replay Mode", selector_options, key="packet_selector")
    st.session_state.selected_packet_id = selected

    filtered_packets = packets
    if selected != "All":
        filtered_packets = [p for p in packets if str(p.get("id")) == selected]

    for packet in filtered_packets:
        packet_id = packet.get("id", "unknown")
        packet_type = packet.get("type", "general")
        task = packet.get("task", "")
        matched_result = result_lookup.get(packet_id, {})
        agents_used = matched_result.get("agents_used", [])

        with st.container(border=True):
            left, right = st.columns([3, 1.2])
            with left:
                st.markdown(f"## Packet {packet_id}")
                st.markdown(get_packet_type_badge(packet_type), unsafe_allow_html=True)
                st.markdown(f"**Task:** {task}")
            with right:
                st.markdown("**Routed Agents**")
                if agents_used:
                    for agent in agents_used:
                        st.markdown(f'<span class="agent-pill">{agent}</span>', unsafe_allow_html=True)
                else:
                    st.caption("No agents routed")

def render_routing_graph_tab(run_data: dict) -> None:
    st.markdown('<div class="section-title">🕸️ Cognitive Routing Map</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Live routing path from query to packets, agents, consensus, and memory.</div>', unsafe_allow_html=True)

    packets = run_data.get("packets", [])
    results = filter_results_by_packet(run_data.get("results", []), st.session_state.selected_packet_id)

    graph_lines = [
        "digraph G {",
        'rankdir=LR;',
        'node [shape=box, style="rounded,filled", fontname="Helvetica"];',
        'Query [label="User Query", fillcolor="#DCE6F2"];',
        'Packetizer [label="Packetizer", fillcolor="#DCE6F2"];',
        'Consensus [label="Consensus", fillcolor="#DCE6F2"];',
        'Memory [label="Memory", fillcolor="#DCE6F2"];',
        "Query -> Packetizer;",
    ]

    relevant_packet_ids = {r.get("packet_id") for r in results} if st.session_state.selected_packet_id != "All" else None

    for packet in packets:
        packet_id = packet.get("id", "unknown")
        if relevant_packet_ids is not None and packet_id not in relevant_packet_ids:
            continue
        packet_type = packet.get("type", "general")
        packet_node = f'Packet{packet_id}'
        graph_lines.append(f'{packet_node} [label="Packet {packet_id}\\nType: {packet_type}", fillcolor="#ECECEC"];')
        graph_lines.append(f"Packetizer -> {packet_node};")

    for result in results:
        packet_id = result.get("packet_id", "unknown")
        packet_node = f"Packet{packet_id}"
        for output in result.get("outputs", []):
            agent_name = output.get("agent", "unknown_agent")
            safe_agent_node = f'{agent_name}_{packet_id}'.replace("-", "_")
            fill = "#EDE3D3" if not output.get("fallback_used") else "#FDE2E2"
            graph_lines.append(f'{safe_agent_node} [label="{agent_name}", fillcolor="{fill}"];')
            graph_lines.append(f"{packet_node} -> {safe_agent_node};")
            graph_lines.append(f"{safe_agent_node} -> Consensus;")

    graph_lines.append("Consensus -> Memory;")
    graph_lines.append("}")

    st.graphviz_chart("\n".join(graph_lines), use_container_width=True)

    st.markdown(
        """
        <div class="legend-box">
            <b>Routing Legend</b><br><br>
            • Blue-gray nodes = core orchestration stages<br>
            • Light gray nodes = cognitive packets<br>
            • Beige nodes = primary agent execution<br>
            • Light red nodes = fallback agent execution
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_execution_tab(results: list) -> None:
    st.markdown('<div class="section-title">⚙️ Agent Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Deep view of each agent execution, latency, and contribution.</div>', unsafe_allow_html=True)

    results = filter_results_by_packet(results, st.session_state.selected_packet_id)

    if not results:
        st.warning("No execution results available.")
        return

    st.markdown("### Agent Status Scorecards")
    summary = get_agent_status_summary(results)
    cols = st.columns(max(1, min(4, len(summary) if summary else 1)))
    for idx, (agent, stats) in enumerate(summary.items()):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                st.markdown(f"**{agent}**")
                st.markdown(f"Success: {stats['success']}")
                st.markdown(f"Failed: {stats['failed']}")

    for result in results:
        packet_id = result.get("packet_id", "unknown")
        packet_type = result.get("packet_type", "general")
        status = result.get("status", "unknown")

        with st.expander(f"Packet {packet_id} • {packet_type} • {status}", expanded=False):
            st.markdown(f"**Task:** {result.get('task', '')}")
            st.markdown(f"**Fallback Used:** {'Yes' if result.get('fallback_used', False) else 'No'}")
            st.markdown(f"**Agents Used:** {', '.join(result.get('agents_used', [])) or 'None'}")

            for output in result.get("outputs", []):
                with st.container(border=True):
                    c1, c2, c3 = st.columns([2, 1, 1])
                    c1.markdown(f"### 🤖 {output.get('agent', 'unknown_agent')}")
                    c2.markdown(get_status_badge(output.get("status", "unknown")), unsafe_allow_html=True)
                    latency = output.get("latency")
                    c3.markdown(f"**Latency:** {latency}s" if latency is not None else "**Latency:** N/A")

                    if output.get("fallback_used"):
                        st.warning(f"Fallback triggered from `{output.get('fallback_from')}`")

                    result_text = output.get("output", "")
                    if isinstance(result_text, dict):
                        st.json(result_text)
                    else:
                        st.markdown(result_text)

def render_final_tab(run_data: dict) -> None:
    st.markdown('<div class="section-title">🎯 Final Intelligence Report</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Decision-oriented final synthesis from the multi-agent system.</div>', unsafe_allow_html=True)

    report = parse_report_sections(run_data.get("final_answer", ""))

    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    st.markdown(f"**Query:** {run_data.get('query', '')}")
    st.markdown(get_confidence_badge(run_data.get("confidence", "Low")), unsafe_allow_html=True)
    st.divider()

    if report.get("Executive Summary"):
        st.markdown("### Executive Summary")
        st.markdown(report["Executive Summary"])

    if report.get("Key Drivers"):
        st.markdown("### Key Drivers")
        st.markdown(report["Key Drivers"])

    if report.get("Risks / Uncertainties"):
        st.markdown("### Risks / Uncertainties")
        st.markdown(report["Risks / Uncertainties"])

    if report.get("Confidence"):
        st.markdown("### Confidence")
        st.markdown(report["Confidence"])

    st.markdown("### Analyst Note")
    risk_level = derive_risk_level(run_data.get("final_answer", ""))
    st.markdown(
        f"This report was generated through a multi-agent pipeline with **{run_data.get('confidence', 'Low')} confidence** and an inferred **{risk_level} risk posture**."
    )

    if not any(report.values()):
        st.markdown(run_data.get("final_answer", "No final answer generated."))

    st.markdown("</div>", unsafe_allow_html=True)

def render_logs_tab(logs: list) -> None:
    st.markdown('<div class="section-title">📝 Execution Timeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Chronological view of packetization, routing, execution, and memory events.</div>', unsafe_allow_html=True)

    if not logs:
        st.info("No logs available for this run.")
        return

    grouped = group_logs(logs)
    for stage, items in grouped.items():
        st.markdown(f"### {stage}")
        for idx, log in enumerate(items, start=1):
            st.markdown(
                f"""
                <div class="timeline-item">
                    <div class="tiny-label">{stage} • Event {idx}</div>
                    <code>{log}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )

def render_memory_tab() -> None:
    st.markdown('<div class="section-title">🧠 Memory Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Historical runs and retained intelligence traces.</div>', unsafe_allow_html=True)

    recent_items = get_recent_memory(limit=10)
    if not recent_items:
        st.info("No memory entries found.")
        return

    for item in reversed(recent_items):
        with st.container(border=True):
            st.markdown(f"**Query:** {item.get('query', 'Unknown query')}")
            st.caption(f"Timestamp: {item.get('timestamp', 'Unknown time')}")
            metadata = item.get("metadata", {})
            fallback_flag = "Yes" if any(r.get("fallback_used", False) for r in metadata.get("results", [])) else "No"
            st.markdown(
                f"{get_confidence_badge(metadata.get('confidence', 'N/A'))} "
                f'<span class="status-badge badge-blue">Packets: {metadata.get("num_packets", "N/A")}</span>'
                f'<span class="status-badge badge-purple">Results: {metadata.get("num_results", "N/A")}</span>'
                f'<span class="status-badge badge-yellow">Fallback: {fallback_flag}</span>',
                unsafe_allow_html=True,
            )

def render_architecture_mode() -> None:
    st.markdown("### 🏗️ Architecture Mode")
    st.markdown(
        """
- **Frontend:** Streamlit  
- **Orchestration:** LangGraph  
- **LLM Backend:** Ollama  
- **Reasoning:** Multi-Agent Cognitive Pipeline  
- **Memory:** Local persistent memory, Chroma-ready  
- **Domain:** Financial Intelligence / Fintech Analysis
        """
    )

def render_innovation_mode() -> None:
    st.markdown("### 💡 Innovation Highlights")
    st.markdown(
        """
- Query packetization into financial reasoning units  
- Dynamic packet-to-agent routing  
- Multi-agent execution and fallback recovery  
- Consensus-based final intelligence synthesis  
- Explainable dashboard with routing trace and logs  
- Persistent run memory for future optimization
        """
    )

# -----------------------------
# App
# -----------------------------
render_top_status_bar()

if not st.session_state.logged_in:
    st.title("🔐 FinIntel OS Login")
    st.caption(f"API Endpoint: {API_URL}")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Login", use_container_width=True):
            if user == "admin" and pwd == "admin123":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Invalid credentials")
    with col2:
        if st.button("Demo Mode", use_container_width=True):
            st.session_state.logged_in = True
            st.rerun()
    st.stop()

render_sidebar()
render_header()
render_quick_queries()

if st.session_state.pending_query_text is not None:
    st.session_state.query_text = st.session_state.pending_query_text
    st.session_state.pending_query_text = None

query = st.text_area(
    "Enter a financial intelligence query",
    placeholder="Example: How will AI adoption affect banking stocks, fintech lenders, and public market valuations over the next 5 years?",
    height=120,
    key="query_text",
)

preset_cols = st.columns(3)
for idx, demo_query in enumerate(DEMO_QUERIES):
    if preset_cols[idx].button(f"Use Demo Query {idx+1}", key=f"preset_{idx}", use_container_width=True):
        st.session_state.pending_query_text = demo_query
        st.rerun()

st.caption(f"API Endpoint: {API_URL}")

run_clicked = st.button("Run Intelligence System", type="primary", use_container_width=False)

if run_clicked:
    clean_query = st.session_state.query_text.strip()
    if not clean_query:
        st.warning("Please enter a query.")
        st.stop()

    progress_placeholder = st.empty()
    progress_steps = [
        "Query Received",
        "Packetizing Problem",
        "Routing to Agents",
        "Running Specialists",
        "Building Consensus",
        "Writing Memory",
        "Intelligence Ready",
    ]
    for idx, step in enumerate(progress_steps, start=1):
        progress_placeholder.info(f"Step {idx}/{len(progress_steps)} • {step}")
        time.sleep(0.08)

    try:
        with st.spinner("Running packetization, routing, multi-agent execution, consensus, and memory..."):
            st.session_state.last_run = run_pipeline(clean_query)
        progress_placeholder.success("Run completed successfully.")
    except Exception as e:
        progress_placeholder.empty()
        st.error(f"⚠️ Backend Error: {str(e)}")

if st.session_state.last_run:
    run_data = st.session_state.last_run
    render_top_metrics(run_data)
    render_phase_strip(run_data)
    render_fallback_banner(run_data.get("results", []))

    if st.session_state.viva_mode:
        viva_tabs = st.tabs(["🎯 Final Report", "🕸️ Routing Map", "💡 Innovation", "🏗️ Architecture"])
        with viva_tabs[0]:
            render_final_tab(run_data)
        with viva_tabs[1]:
            render_routing_graph_tab(run_data)
        with viva_tabs[2]:
            render_innovation_mode()
        with viva_tabs[3]:
            render_architecture_mode()
    elif st.session_state.presentation_mode:
        tabs = st.tabs(["📊 Executive Dashboard", "🕸️ Routing Map", "🎯 Final Report"])
        with tabs[0]:
            render_summary_tab(run_data)
        with tabs[1]:
            render_routing_graph_tab(run_data)
        with tabs[2]:
            render_final_tab(run_data)
    else:
        tab_labels = [
            "📊 Executive Dashboard",
            "📦 Packets",
            "🕸️ Routing Map",
            "⚙️ Agent Insights",
            "🎯 Final Report",
            "📝 Logs",
            "🧠 Memory",
            "🏗️ Architecture",
            "💡 Innovation",
        ]
        tabs = st.tabs(tab_labels)

        with tabs[0]:
            render_summary_tab(run_data)
        with tabs[1]:
            render_packets_tab(run_data.get("packets", []), run_data.get("results", []))
        with tabs[2]:
            render_routing_graph_tab(run_data)
        with tabs[3]:
            render_execution_tab(run_data.get("results", []))
        with tabs[4]:
            render_final_tab(run_data)
        with tabs[5]:
            render_logs_tab(run_data.get("logs", []))
        with tabs[6]:
            render_memory_tab()
        with tabs[7]:
            render_architecture_mode()
        with tabs[8]:
            render_innovation_mode()

        if st.session_state.technical_mode:
            st.markdown("---")
            st.markdown("### 🧪 Technical Snapshot")
            col1, col2 = st.columns(2)
            with col1:
                st.json(run_data.get("packets", []))
            with col2:
                st.json(run_data.get("results", []))
else:
    st.info("Run a financial intelligence query to activate the intelligence dashboard.")
