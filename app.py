import time
import streamlit as st
from agent import answer_followup_question, run_research_agent

st.set_page_config(
    page_title="TechBrief AI | Research Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- CUSTOM CSS ANIMATIONS & EFFECTS ----------------
st.markdown(
    """
    <style>
    @keyframes fadeSlideUp {
        from {
            opacity: 0;
            transform: translateY(14px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes gradientFlow {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa, #a78bfa, #34d399, #60a5fa);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradientFlow 6s ease infinite;
        margin-bottom: 0.2rem;
    }

    .hero-subtitle {
        font-size: 1.02rem;
        opacity: 0.85;
        margin-bottom: 1.2rem;
        animation: fadeSlideUp 0.6s ease-out;
    }

    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 14px;
        padding: 14px 18px;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        animation: fadeSlideUp 0.5s ease-out;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.55rem !important;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        border-color: rgba(96, 165, 250, 0.65);
        box-shadow: 0 8px 24px rgba(59, 130, 246, 0.18);
    }

    div.stButton > button {
        border-radius: 10px;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(96, 165, 250, 0.22);
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px !important;
        animation: fadeSlideUp 0.6s ease-out;
        transition: border-color 0.25s ease;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(167, 139, 250, 0.6) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state
if "history" not in st.session_state:
    st.session_state.history = []
if "active_brief" not in st.session_state:
    st.session_state.active_brief = None
if "active_mode" not in st.session_state:
    st.session_state.active_mode = "Quick Snapshot (Executive)"
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""
if "animate_summary" not in st.session_state:
    st.session_state.animate_summary = False
if "qa_history" not in st.session_state:
    st.session_state.qa_history = {}  # topic_lower -> list of {"q": str, "a": str}


def brief_to_markdown(brief) -> str:
    """Convert a ResearchBrief object into a clean downloadable Markdown report."""
    highlights = "\n".join([f"- {h}" for h in brief.key_highlights])
    risks = "\n".join([f"- {r}" for r in brief.opportunities_or_risks])
    sources = "\n".join([f"- {s}" for s in brief.sources]) if brief.sources else "- None"
    return (
        f"# {brief.topic}\n\n"
        f"**Overall Sentiment:** {brief.overall_sentiment}\n\n"
        f"## Executive Summary\n{brief.executive_summary}\n\n"
        f"## Key Highlights\n{highlights}\n\n"
        f"## Opportunities & Risks\n{risks}\n\n"
        f"## Sources\n{sources}\n"
    )


def stream_text(text: str):
    """Generator for smooth typewriter effect on Executive Summary."""
    for word in text.split(" "):
        yield word + " "
        time.sleep(0.025)


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## ⚡ TechBrief AI")
    st.caption("Autonomous Live Web Research Agent")
    st.divider()

    st.markdown("### 🎯 Research Mode")
    selected_mode = st.radio(
        "Choose brief depth & perspective:",
        options=[
            "Quick Snapshot (Executive)",
            "Deep Technical Dive",
            "Investor / Business Angle",
        ],
        index=0,
        label_visibility="collapsed",
    )
    st.divider()

    st.markdown("### ⚙️ Engine Specs")
    st.markdown(
        """
        - **Model:** `qwen/qwen3.8-27b` (Groq)
        - **Search:** `ddgs` (Multi-backend fallback)
        - **Schema:** Pydantic `BaseModel`
        - **Temp:** `0.0` (Deterministic)
        """
    )
    st.divider()

    st.markdown("### 🕒 Recent Briefs")
    if not st.session_state.history:
        st.caption("No research run yet in this session.")
    else:
        for idx, item in enumerate(reversed(st.session_state.history)):
            if st.button(f"📄 {item['topic']}", key=f"hist_{idx}", use_container_width=True):
                st.session_state.active_brief = item["brief"]
                st.session_state.active_mode = item.get("mode", "Quick Snapshot (Executive)")
                st.session_state.animate_summary = False
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.active_brief = None
            st.session_state.qa_history = {}
            st.rerun()

# ---------------- MAIN HEADER ----------------
st.markdown('<div class="hero-title">⚡ TechBrief AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Generate structured, source-backed intelligence briefs from the live web — '
    'engineered for <b>zero API cost</b> and <b>strict Pydantic schema validation</b>.</div>',
    unsafe_allow_html=True,
)

# Quick-try sample buttons
st.markdown("**Quick Try:**")
sample_cols = st.columns(3)
samples = [
    "OpenAI vs Groq inference speed",
    "LangGraph vs CrewAI 2026",
    "ChatGPT Astra 6.3 model",
]
selected_sample = None
for col, sample in zip(sample_cols, samples):
    if col.button(sample, use_container_width=True):
        selected_sample = sample

# Search input bar
col_in, col_btn = st.columns([4, 1])
with col_in:
    topic = st.text_input(
        "Research Topic",
        value=selected_sample if selected_sample else st.session_state.topic_input,
        placeholder="Enter a company, AI model, or technology...",
        label_visibility="collapsed",
    )
with col_btn:
    run_btn = st.button("Generate Brief", type="primary", use_container_width=True)

# Trigger research with live status stepper
if run_btn or selected_sample:
    active_topic = (selected_sample or topic).strip()
    st.session_state.topic_input = active_topic
    if not active_topic:
        st.warning("Please enter a topic first.")
    else:
        with st.status(f"Researching **{active_topic}** ({selected_mode})...", expanded=True) as status:
            try:
                st.write("🔎 Querying live web via multi-backend `ddgs` search...")
                brief = run_research_agent(active_topic, mode=selected_mode)
                st.write("🧠 Structuring & validating output with Pydantic `BaseModel`...")
                time.sleep(0.3)
                status.update(label="Research brief ready!", state="complete", expanded=False)

                st.session_state.active_brief = brief
                st.session_state.active_mode = selected_mode
                st.session_state.animate_summary = True
                if not any(h["topic"].lower() == active_topic.lower() for h in st.session_state.history):
                    st.session_state.history.append(
                        {"topic": active_topic, "brief": brief, "mode": selected_mode}
                    )
                st.toast("Brief generated successfully!", icon="✅")
                st.rerun()
            except Exception as e:
                status.update(label="Failed to generate brief", state="error", expanded=True)
                st.error(f"Error generating brief: {e}")

# ---------------- RESULTS DASHBOARD ----------------
brief = st.session_state.active_brief
if brief:
    st.divider()
    st.subheader(f"📌 {brief.topic}")
    st.caption(f"Mode: **{st.session_state.active_mode}**")

    sentiment_emoji = {
        "Positive": "🟢 Positive",
        "Neutral": "⚪ Neutral",
        "Mixed": "🟡 Mixed",
        "Negative": "🔴 Negative",
    }.get(brief.overall_sentiment, brief.overall_sentiment)

    # Top KPI Metric Strip
    m1, m2, m3, m4 = st.columns([1.6, 1, 1, 1])
    m1.metric("Sentiment", sentiment_emoji)
    m2.metric("Key Highlights", len(brief.key_highlights))
    m3.metric("Risks / Opps", len(brief.opportunities_or_risks))
    m4.metric("Verified Sources", len(brief.sources))

    # Tabbed Content Area
    tab_overview, tab_qa, tab_sources, tab_json = st.tabs(
        ["📋 Overview", "💬 Ask About This Brief", "🔗 Sources", "💻 Raw JSON & Export"]
    )

    with tab_overview:
        with st.container(border=True):
            st.markdown("#### 📝 Executive Summary")
            if st.session_state.animate_summary:
                st.write_stream(stream_text(brief.executive_summary))
                st.session_state.animate_summary = False
            else:
                st.write(brief.executive_summary)

        left, right = st.columns(2)
        with left:
            with st.container(border=True):
                st.markdown("#### 🔑 Key Highlights")
                for item in brief.key_highlights:
                    st.markdown(f"- {item}")
        with right:
            with st.container(border=True):
                st.markdown("#### ⚖️ Opportunities & Risks")
                for item in brief.opportunities_or_risks:
                    st.markdown(f"- {item}")

    with tab_qa:
        topic_key = brief.topic.strip().lower()
        if topic_key not in st.session_state.qa_history:
            st.session_state.qa_history[topic_key] = []

        st.markdown("Ask a follow-up question answered strictly from this brief (no extra web search):")
        with st.form(key=f"qa_form_{topic_key}", clear_on_submit=True):
            user_q = st.text_input(
                "Your question",
                placeholder="e.g., What is the biggest risk mentioned here?",
                label_visibility="collapsed",
            )
            ask_btn = st.form_submit_button("Ask", type="primary")

        if ask_btn and user_q.strip():
            with st.spinner("Analyzing brief..."):
                try:
                    ans = answer_followup_question(brief, user_q.strip())
                    st.session_state.qa_history[topic_key].append({"q": user_q.strip(), "a": ans})
                except Exception as e:
                    st.error(f"Could not answer question: {e}")

        for pair in reversed(st.session_state.qa_history[topic_key]):
            with st.container(border=True):
                st.markdown(f"**Q:** {pair['q']}")
                st.markdown(f"**A:** {pair['a']}")

    with tab_sources:
        with st.container(border=True):
            if brief.sources:
                for i, src in enumerate(brief.sources, start=1):
                    st.markdown(f"**{i}.** {src}")
            else:
                st.caption("No sources returned for this brief.")

    with tab_json:
        json_str = brief.model_dump_json(indent=2)
        md_str = brief_to_markdown(brief)
        file_slug = brief.topic.strip().lower().replace(" ", "_")

        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                "📥 Download JSON",
                data=json_str,
                file_name=f"{file_slug}_brief.json",
                mime="application/json",
                use_container_width=True,
            )
        with dl2:
            st.download_button(
                "📝 Download Markdown (.md)",
                data=md_str,
                file_name=f"{file_slug}_brief.md",
                mime="text/markdown",
                use_container_width=True,
            )

        st.code(json_str, language="json")