import csv
import html
import io
import uuid
from datetime import datetime
import streamlit as st
from docx import Document
from fpdf import FPDF
from agent import answer_followup_question, run_research_agent
from mission_history import clear_mission_history, save_mission, sync_mission_history

st.set_page_config(
    page_title="TechBrief AI | Mission Control",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------- CHRONICLE-STYLE DARK SLATE CSS ----------------
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #171f33 0%, #0d1321 55%, #0a0f1c 100%);
        color: #e2e8f0;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1320px;
    }

    /* Header Bar */
    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 0.4rem;
    }
    .brand-icon {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: linear-gradient(135deg, #6366f1, #818cf8);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        color: #ffffff;
        font-size: 1.1rem;
        box-shadow: 0 0 18px rgba(99, 102, 241, 0.45);
    }
    .brand-title {
        font-size: 1.35rem;
        font-weight: 800;
        letter-spacing: 0.04em;
        color: #f8fafc;
        line-height: 1.1;
    }
    .brand-sub {
        font-size: 0.78rem;
        color: #94a3b8;
        margin-top: 2px;
    }

    /* Cards */
    .mc-card {
        background: rgba(20, 27, 45, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 16px;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.28);
    }
    .mc-card-title {
        font-size: 0.96rem;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
    }
    .count-pill {
        background: rgba(99, 102, 241, 0.22);
        color: #a5b4fc;
        border: 1px solid rgba(99, 102, 241, 0.4);
        font-size: 0.75rem;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 999px;
    }

    /* Mini Stat Boxes */
    .stat-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-top: 12px;
    }
    .stat-box {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
    }
    .stat-val {
        font-size: 1.25rem;
        font-weight: 700;
        color: #60a5fa;
        line-height: 1.1;
    }
    .stat-val.amber { color: #fbbf24; }
    .stat-lbl {
        font-size: 0.7rem;
        color: #94a3b8;
        margin-top: 3px;
    }

    /* Mission ID */
    .mission-id {
        font-family: monospace;
        font-size: 0.72rem;
        color: #94a3b8;
        margin-top: 10px;
    }

    /* Segregated History Group Header */
    .history-group-label {
        font-size: 0.68rem;
        font-weight: 700;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 10px 0 6px 2px;
    }

    /* Live Activity Feed */
    .activity-item {
        border-left: 2px solid #334155;
        padding-left: 12px;
        margin-bottom: 12px;
    }
    .activity-item.latest {
        border-left-color: #6366f1;
    }
    .activity-msg {
        font-size: 0.82rem;
        color: #cbd5e1;
        line-height: 1.3;
    }
    .activity-time {
        font-size: 0.68rem;
        color: #94a3b8;
        font-family: monospace;
        margin-top: 2px;
    }
    .live-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 8px #22c55e;
        margin-left: 6px;
    }

    /* Research Findings Table (Desktop + Mobile Responsive) */
    .table-wrap {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
    }
    .findings-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.84rem;
    }
    .findings-table th {
        text-align: left;
        color: #94a3b8;
        font-weight: 600;
        font-size: 0.75rem;
        padding: 10px 8px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    }
    .findings-table td {
        padding: 12px 8px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.08);
        vertical-align: middle;
        color: #cbd5e1;
    }
    .findings-table tr:hover td {
        background: rgba(99, 102, 241, 0.06);
    }
    .f-name {
        font-weight: 700;
        color: #f1f5f9;
        white-space: nowrap;
    }
    .q-wrap {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 105px;
    }
    .q-track {
        flex: 1;
        height: 6px;
        background: rgba(148, 163, 184, 0.18);
        border-radius: 999px;
        overflow: hidden;
    }
    .q-fill {
        height: 100%;
        background: linear-gradient(90deg, #10b981, #34d399);
        border-radius: 999px;
    }
    .q-fill.partial {
        background: linear-gradient(90deg, #f59e0b, #fbbf24);
    }
    .badge-verified {
        background: rgba(16, 185, 129, 0.14);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
        font-size: 0.7rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        white-space: nowrap;
    }
    .badge-partial {
        background: rgba(245, 158, 11, 0.14);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.35);
        font-size: 0.7rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        white-space: nowrap;
    }

    /* Mobile Card Fallback for Findings Table */
    @media (max-width: 768px) {
        .findings-table thead {
            display: none;
        }
        .findings-table, .findings-table tbody, .findings-table tr, .findings-table td {
            display: block;
            width: 100%;
        }
        .findings-table tr {
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 12px;
            padding: 12px 14px;
            margin-bottom: 12px;
        }
        .findings-table td {
            padding: 4px 0;
            border: none;
        }
        .findings-table td.col-idx {
            display: none;
        }
        .f-name {
            white-space: normal;
            font-size: 0.94rem;
            margin-bottom: 4px;
        }
        .q-wrap {
            margin-top: 6px;
        }
    }

    /* Buttons */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #6366f1, #4f46e5) !important;
        border: none !important;
        color: white !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    div.stButton > button[kind="secondary"] {
        background: rgba(15, 23, 42, 0.75) !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        color: #cbd5e1 !important;
        border-radius: 9px !important;
        text-align: left !important;
        font-size: 0.8rem !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        border-color: #6366f1 !important;
        color: #ffffff !important;
    }
    div.stDownloadButton > button {
        background: rgba(30, 41, 59, 0.85) !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        color: #e2e8f0 !important;
        border-radius: 9px !important;
        font-size: 0.82rem !important;
    }
    div.stDownloadButton > button:hover {
        border-color: #6366f1 !important;
        color: #ffffff !important;
    }
    .brief-topic { font-size: clamp(1.5rem, 3vw, 2.4rem); line-height: 1.15; overflow-wrap: anywhere; padding: 0; color: #f8fafc; }
    .brief-meta { margin: .6rem 0 1rem; color: #a5b4fc; font-size: .85rem; }
    .brief-summary { max-width: 75ch; font-size: 1rem; line-height: 1.65; color: #e2e8f0; }
    .findings-heading { font-size: 1.1rem; padding: 1rem 0 .5rem; }
    .mobile-quality { display: none; }
    .st-key-launch_topic [data-testid="stTextInputRootElement"]:focus-within,
    .st-key-launch_mode div:has(> input[role="combobox"]):is(:focus-within, [data-focus-within]) {
        border-color: #a5b4fc;
        box-shadow: 0 0 0 1px #a5b4fc;
    }
    :is(.st-key-new_mission, .st-key-run_mission) button:enabled:is(:hover, :focus-visible) {
        box-shadow: 0 0 0 1px #a5b4fc, 0 0 18px rgba(99, 102, 241, 0.65);
    }
    @media (prefers-reduced-motion: no-preference) {
        :is(.st-key-new_mission, .st-key-run_mission) button {
            transition: box-shadow 180ms ease-out;
        }
        .q-fill { transition: width 180ms ease-out; }
    }
    @media (prefers-reduced-motion: reduce) {
        .live-dot, .q-fill { animation: none; transition: none; }
    }
    @media (max-width: 768px) {
        .mobile-quality { display: block; font-size: .78rem; color: #94a3b8; }
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .brief-topic) {
            flex-direction: column-reverse;
        }
        [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .brief-topic) > [data-testid="stColumn"] {
            width: 100%; flex: auto;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- SESSION STATE ----------------
if "mission_id" not in st.session_state:
    st.session_state.mission_id = f"tb_{uuid.uuid4().hex[:8]}"
if "active_brief" not in st.session_state:
    st.session_state.active_brief = None
if "active_mode" not in st.session_state:
    st.session_state.active_mode = "Quick Snapshot (Executive)"
if "phase" not in st.session_state:
    st.session_state.phase = "Ready"
if "phase_msg" not in st.session_state:
    st.session_state.phase_msg = "Enter a topic to launch a live research mission."
if "progress" not in st.session_state:
    st.session_state.progress = 0
if "activity_log" not in st.session_state:
    st.session_state.activity_log = [
        {"time": datetime.now().strftime("%H:%M:%S"), "msg": "Connected to mission stream"}
    ]
if "qa_history" not in st.session_state:
    st.session_state.qa_history = {}
if "mission_history" not in st.session_state:
    st.session_state.mission_history = []
sync_mission_history()
history_syncing = st.session_state.get("history_ack") != st.session_state.history_command["id"]


# ---------------- EXPORT HELPERS ----------------
def _safe_latin1(text: str) -> str:
    return text.encode("latin-1", "replace").decode("latin-1")


def brief_to_markdown(brief) -> str:
    findings_md = "\n".join(
        [f"- **{f.name}** ({f.quality_score}% · {f.status}): {f.description}" for f in brief.findings]
    )
    sources_md = "\n".join([f"- {s}" for s in brief.sources]) if brief.sources else "- None"
    return (
        f"# {brief.topic}\n\n"
        f"**Sentiment:** {brief.overall_sentiment}\n\n"
        f"## Executive Summary\n{brief.executive_summary}\n\n"
        f"## Structured Findings\n{findings_md}\n\n"
        f"## Sources\n{sources_md}\n"
    )


def brief_to_csv(brief) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["#", "Name", "Description", "Quality", "Status"])
    for idx, f in enumerate(brief.findings, start=1):
        writer.writerow([idx, f.name, f.description, f"{f.quality_score}%", f.status])
    return output.getvalue()


def brief_to_pdf(brief) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    w = pdf.epw

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(w, 9, _safe_latin1(brief.topic), new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        w, 7, _safe_latin1(f"Overall Sentiment: {brief.overall_sentiment}"), new_x="LMARGIN", new_y="NEXT"
    )
    pdf.ln(3)

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 12)
    pdf.multi_cell(w, 8, "Executive Summary", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(w, 6, _safe_latin1(brief.executive_summary), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 12)
    pdf.multi_cell(w, 8, "Structured Findings", new_x="LMARGIN", new_y="NEXT")

    for idx, f in enumerate(brief.findings, start=1):
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(
            w, 6, _safe_latin1(f"{idx}. {f.name} [{f.status} | {f.quality_score}%]"), new_x="LMARGIN", new_y="NEXT"
        )
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(w, 5.5, _safe_latin1(f.description), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.5)

    if brief.sources:
        pdf.ln(2)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 12)
        pdf.multi_cell(w, 8, "Sources", new_x="LMARGIN", new_y="NEXT")

        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(w, 6, _safe_latin1(", ".join(brief.sources)), new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())


def brief_to_docx(brief) -> bytes:
    doc = Document()
    doc.add_heading(brief.topic, level=1)
    doc.add_paragraph(f"Overall Sentiment: {brief.overall_sentiment}")

    doc.add_heading("Executive Summary", level=2)
    doc.add_paragraph(brief.executive_summary)

    doc.add_heading("Structured Findings", level=2)
    for f in brief.findings:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(f"{f.name} ({f.status} — {f.quality_score}%): ")
        run.bold = True
        p.add_run(f.description)

    if brief.sources:
        doc.add_heading("Sources", level=2)
        doc.add_paragraph(", ".join(brief.sources))

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def add_log(msg: str):
    st.session_state.activity_log.insert(
        0, {"time": datetime.now().strftime("%H:%M:%S"), "msg": msg}
    )
    st.session_state.activity_log = st.session_state.activity_log[:8]


# ---------------- TOP HEADER BAR ----------------
h_left, h_right = st.columns([5, 1])
with h_left:
    st.markdown(
        """
        <div class="brand-row">
            <div class="brand-icon">✓</div>
            <div>
                <div class="brand-title">TECHBRIEF AI</div>
                <div class="brand-sub">Autonomous Live Research Agent</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h_right:
    if st.button("New Mission", key="new_mission", type="secondary", use_container_width=True):
        st.session_state.mission_id = f"tb_{uuid.uuid4().hex[:8]}"
        st.session_state.active_brief = None
        st.session_state.phase = "Ready"
        st.session_state.launch_topic = ""
        st.session_state.phase_msg = "Awaiting new research topic."
        st.session_state.progress = 0
        st.session_state.activity_log = [
            {"time": datetime.now().strftime("%H:%M:%S"), "msg": f"Mission {st.session_state.mission_id} created"}
        ]
        st.rerun()

# ---------------- MISSION LAUNCH BAR ----------------
with st.container():
    c_topic, c_mode, c_go = st.columns([3.4, 1.8, 1], vertical_alignment="bottom")
    with c_topic:
        topic_input = st.text_input(
            "Research topic",
            key="launch_topic",
            placeholder="Launch research mission (e.g., OpenAI vs Groq inference speed)...",
        )
    with c_mode:
        selected_mode = st.selectbox(
            "Mode",
            [
                "Quick Snapshot (Executive)",
                "Deep Technical Dive",
                "Investor / Business Angle",
            ],
            key="launch_mode",
        )
    with c_go:
        launch_btn = st.button(
            "Run Mission", key="run_mission", type="primary", use_container_width=True,
            disabled=history_syncing,
        )

# ---------------- 2-COLUMN COMMAND CENTER ----------------
col_left, col_right = st.columns([1.15, 2.35], gap="medium")

progress_placeholder = col_left.empty()
activity_placeholder = col_left.empty()
history_container = col_left.container()


def render_left_panel(brief_obj=None):
    total_findings = len(brief_obj.findings) if brief_obj else 0
    avg_q = (
        round(sum(f.quality_score for f in brief_obj.findings) / total_findings, 1)
        if total_findings > 0
        else 0.0
    )
    pct = st.session_state.progress

    with progress_placeholder.container():
        st.markdown(
            f"""
            <div class="mc-card">
                <div class="mc-card-title">📊 Mission Progress</div>
                <div style="font-weight:700; color:#60a5fa; font-size:0.95rem;">{html.escape(st.session_state.phase)}</div>
                <div style="font-size:0.78rem; color:#94a3b8; margin: 2px 0 12px 0;">{html.escape(st.session_state.phase_msg)}</div>
                <div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#94a3b8; margin-bottom:5px;">
                    <span>Progress</span><span>{pct}%</span>
                </div>
                <div class="q-track" style="height:7px;">
                    <div class="q-fill" style="width:{pct}%; background: linear-gradient(90deg, #6366f1, #38bdf8);"></div>
                </div>
                <div class="stat-grid">
                    <div class="stat-box">
                        <div class="stat-val">{avg_q:.1f}%</div>
                        <div class="stat-lbl">Avg Quality</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-val amber">{len(brief_obj.sources) if brief_obj else 0}</div>
                        <div class="stat-lbl">Sources</div>
                    </div>
                </div>
                <div class="mission-id">Mission ID: {st.session_state.mission_id}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    logs_html = ""
    for i, item in enumerate(st.session_state.activity_log):
        cls = "activity-item latest" if i == 0 else "activity-item"
        logs_html += (
            f'<div class="{cls}">'
            f'<div class="activity-msg">{html.escape(item["msg"])}</div>'
            f'<div class="activity-time">{item["time"]}</div>'
            f"</div>"
        )

    with activity_placeholder.container():
        st.markdown(
            f"""
            <div class="mc-card">
                <div class="mc-card-title">
                    <span>⚡ Live Activity <span class="live-dot"></span></span>
                </div>
                {logs_html}
            </div>
            """,
            unsafe_allow_html=True,
        )


render_left_panel(st.session_state.active_brief)

# ---------------- SEGREGATED MISSION HISTORY PANEL ----------------
with history_container:
    st.markdown(
        f"""
        <div class="mc-card" style="padding-bottom:10px;">
            <div class="mc-card-title">
                <span>🕘 Mission History</span>
                <span class="count-pill">{len(st.session_state.mission_history)}</span>
            </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get("history_storage_failed"):
        st.caption("Browser history storage is unavailable. Changes may not persist.")
    if history_syncing and not st.session_state.mission_history:
        st.caption("Syncing mission history…")
    elif not st.session_state.mission_history:
        st.markdown(
            "<div style='font-size:0.78rem; color:#94a3b8; padding-bottom:6px;'>No past missions yet. Run a topic above to save it here.</div>",
            unsafe_allow_html=True,
        )
    else:
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_entries = [e for e in st.session_state.mission_history if e.get("date", today_str) == today_str]
        earlier_entries = [e for e in st.session_state.mission_history if e.get("date", today_str) != today_str]

        for group_name, entries in [("Today", today_entries), ("Earlier", earlier_entries)]:
            if entries:
                st.markdown(
                    f'<div class="history-group-label">{group_name}</div>',
                    unsafe_allow_html=True,
                )
                for idx, entry in enumerate(entries):
                    short_mode = entry["mode"].split()[0]
                    label = f"{entry['topic'][:24]}{'…' if len(entry['topic']) > 24 else ''} · {short_mode} · {entry['time']}"
                    is_active = st.session_state.mission_id == entry["id"]
                    if st.button(
                        f"{'▶ ' if is_active else ''}{label}",
                        key=f"hist_{group_name}_{entry['id']}_{idx}",
                        type="secondary",
                        use_container_width=True,
                    ):
                        st.session_state.mission_id = entry["id"]
                        st.session_state.active_brief = entry["brief"]
                        st.session_state.active_mode = entry["mode"]
                        st.session_state.phase = "Completed"
                        st.session_state.phase_msg = f"Loaded from history · {entry['mode']}"
                        st.session_state.progress = 100
                        st.session_state.activity_log = list(
                            entry.get("logs", [{"time": entry["time"], "msg": f"Loaded mission: {entry['topic']}"}])
                        )
                        st.rerun()

        if st.button("Clear History", key="clear_hist_btn", use_container_width=True, disabled=history_syncing):
            clear_mission_history()
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- RUN MISSION ----------------
if launch_btn:
    clean_topic = topic_input.strip()
    if not clean_topic:
        st.warning("Please enter a research topic first.")
    else:
        new_id = f"tb_{uuid.uuid4().hex[:8]}"
        st.session_state.active_brief = None
        st.session_state.progress = 0
        st.session_state.mission_id = new_id
        st.session_state.active_mode = selected_mode
        st.session_state.activity_log = []

        def on_agent_event(phase: str, msg: str, pct: int):
            st.session_state.phase = phase
            st.session_state.phase_msg = msg
            st.session_state.progress = pct
            add_log(f"{phase}: {msg}")
            render_left_panel(st.session_state.active_brief)

        try:
            brief = run_research_agent(clean_topic, mode=selected_mode, on_event=on_agent_event)
            st.session_state.active_brief = brief
            st.session_state.phase = "Completed"
            st.session_state.phase_msg = f"Sentiment: {brief.overall_sentiment} · {selected_mode}"
            st.session_state.progress = 100

            # Save to Mission History (with date + isolated activity logs, max 12)
            save_mission(
                {
                    "id": new_id,
                    "topic": brief.topic,
                    "mode": selected_mode,
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "time": datetime.now().strftime("%H:%M"),
                    "brief": brief,
                    "logs": list(st.session_state.activity_log),
                },
            )
            st.rerun()
        except Exception as e:
            st.session_state.phase = "Error"
            st.session_state.phase_msg = str(e)[:100]
            add_log(f"Error: {str(e)[:80]}")
            render_left_panel(st.session_state.active_brief)
            st.error(f"Research failed for {clean_topic}. {e}")

# ---------------- RIGHT PANEL: FINDINGS + EXPORTS + Q&A ----------------
with col_right:
    brief = st.session_state.active_brief
    if not brief and st.session_state.phase == "Error":
        st.info("Retry the topic above or select a previous brief from Mission History.")
    elif not brief:
        st.markdown(
            """
            <div class="mc-card" style="text-align:center; padding:60px 24px;">
                <div style="font-size:2rem; margin-bottom:10px;">🛰️</div>
                <div style="font-size:1.1rem; font-weight:700; color:#f1f5f9;">Mission Control Ready</div>
                <div style="font-size:0.86rem; color:#94a3b8; margin-top:6px;">
                    Enter a topic above and click <b>Run Mission</b> to populate verified research findings, quality bars, and exports.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        # Findings Table Card
        rows_html = ""
        for idx, item in enumerate(brief.findings, start=1):
            is_partial = item.status == "Partial"
            fill_cls = "q-fill partial" if is_partial else "q-fill"
            badge_cls = "badge-partial" if is_partial else "badge-verified"
            rows_html += (
                f"<tr>"
                f"<td class='col-idx' style='color:#94a3b8;'>{idx}</td>"
                f"<td class='f-name'>{html.escape(item.name)}</td>"
                f"<td>{html.escape(item.description)}</td>"
                f"<td><span class='mobile-quality'>Quality</span><div class='q-wrap'><div class='q-track'><div class='{fill_cls}' style='width:{item.quality_score}%;'></div></div>"
                f"<span style='font-size:0.75rem; color:#cbd5e1;'>{item.quality_score}%</span></div></td>"
                f"<td><span class='{badge_cls}'>{html.escape(item.status)}</span></td>"
                f"</tr>"
            )

        st.markdown(
            f"""
            <div class="mc-card">
                <h1 class="brief-topic">{html.escape(brief.topic)}</h1>
                <div class="brief-meta">{html.escape(st.session_state.active_mode)} ? {len(brief.findings)} findings</div>
                <p class="brief-summary">{html.escape(brief.executive_summary)}</p>
                <h2 class="findings-heading">Findings</h2>
                <div class="table-wrap">
                    <table class="findings-table">
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Name</th>
                                <th>Description</th>
                                <th>Quality</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows_html}
                        </tbody>
                    </table>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Exports Card
        slug = brief.topic.strip().lower().replace(" ", "_")
        with st.popover("Download brief"):
            st.download_button(
                "PDF",
                data=brief_to_pdf(brief),
                file_name=f"{slug}_brief.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
            st.download_button(
                "DOCX",
                data=brief_to_docx(brief),
                file_name=f"{slug}_brief.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
            st.download_button(
                "JSON",
                data=brief.model_dump_json(indent=2),
                file_name=f"{slug}_brief.json",
                mime="application/json",
                use_container_width=True,
            )
            st.download_button(
                "CSV",
                data=brief_to_csv(brief),
                file_name=f"{slug}_findings.csv",
                mime="text/csv",
                use_container_width=True,
            )
            st.download_button(
                "Markdown",
                data=brief_to_markdown(brief),
                file_name=f"{slug}_brief.md",
                mime="text/markdown",
                use_container_width=True,
            )

        # Follow-up Q&A Card
        with st.expander("💬 Ask Follow-up Question About This Brief", expanded=False):
            mission_key = st.session_state.mission_id
            if mission_key not in st.session_state.qa_history:
                st.session_state.qa_history[mission_key] = []

            with st.form(key=f"qa_{mission_key}", clear_on_submit=True):
                q_text = st.text_input(
                    "Question",
                    placeholder="e.g., Which finding has the highest impact?",
                    label_visibility="collapsed",
                )
                ask_btn = st.form_submit_button("Ask", type="primary")

            if ask_btn and q_text.strip():
                with st.spinner("Checking brief context..."):
                    ans = answer_followup_question(brief, q_text.strip())
                    st.session_state.qa_history[mission_key].append({"q": q_text.strip(), "a": ans})

            for pair in reversed(st.session_state.qa_history[mission_key]):
                st.markdown(f"**Q:** {pair['q']}")
                st.markdown(f"**A:** {pair['a']}")
                st.divider()
