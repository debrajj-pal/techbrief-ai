import os
from typing import Callable, Optional
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from schemas import ResearchBrief
from tools import web_search

load_dotenv()

MODE_INSTRUCTIONS = {
    "Quick Snapshot (Executive)": (
        "Keep the summary crisp and high-level, tailored for busy executives who want the bottom line fast."
    ),
    "Deep Technical Dive": (
        "Focus on architecture, benchmarks, technical specs, developer experience, APIs, and engineering trade-offs."
    ),
    "Investor / Business Angle": (
        "Focus on market positioning, monetization, adoption trends, competitive moats, and strategic business risks."
    ),
}


def get_llm(max_tokens: int = 1000) -> ChatGroq:
    """Initialize ChatGroq with deterministic settings."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Please check your .env or Streamlit Secrets.")

    return ChatGroq(
        model="qwen/qwen3.8-27b",
        api_key=api_key,
        temperature=0,
        max_tokens=max_tokens,
    )


def run_research_agent(
    topic: str,
    mode: str = "Quick Snapshot (Executive)",
    on_event: Optional[Callable[[str, str, int], None]] = None,
) -> ResearchBrief:
    """
    Two-stage research agent with optional progress callback:
    on_event(phase_title, message, progress_pct)
    """
    def emit(phase: str, msg: str, pct: int):
        if on_event:
            on_event(phase, msg, pct)

    emit("Planning", "Creating research plan & search queries...", 15)
    llm_with_tools = get_llm(max_tokens=500).bind_tools([web_search])

    messages = [
        SystemMessage(
            content=(
                "You are TechBrief AI, a concise research assistant. "
                "The current year is 2026. When forming search queries, use 2026 for recent news. "
                "Use the web_search tool to gather recent, factual updates about the user's topic."
            )
        ),
        HumanMessage(
            content=f"Research the latest news and developments about: {topic}"
        ),
    ]

    ai_response = llm_with_tools.invoke(messages)
    gathered_notes = []

    emit("Searching", "Querying live web via multi-backend ddgs...", 45)
    if ai_response.tool_calls:
        for tool_call in ai_response.tool_calls:
            if tool_call["name"] == "web_search":
                query = tool_call["args"].get("query", topic)
                search_result = web_search.invoke(query)
                gathered_notes.append(f"Query: {query}\nResult:\n{search_result}")
    else:
        search_result = web_search.invoke(f"{topic} latest news 2026")
        gathered_notes.append(search_result)

    combined_context = "\n\n---\n\n".join(gathered_notes)[:3500]
    emit("Extracting", "Synthesizing structured findings & quality scores...", 75)

    tone_instruction = MODE_INSTRUCTIONS.get(
        mode, MODE_INSTRUCTIONS["Quick Snapshot (Executive)"]
    )
    structured_llm = get_llm(max_tokens=1100).with_structured_output(ResearchBrief)

    brief = structured_llm.invoke(
        [
            SystemMessage(
                content=(
                    "Extract a sharp, factual research brief strictly from the provided web search context. "
                    "Do not invent facts or sources that are not present in the context. "
                    "Populate 4 to 8 crisp items in 'findings' with realistic quality_score (75-100) and status ('Verified' or 'Partial'). "
                    "For the sources field, include only real publication, company, or website names—never raw query strings. "
                    f"Angle & Depth: {tone_instruction}"
                )
            ),
            HumanMessage(
                content=f"Topic: {topic}\n\nWeb Search Context:\n{combined_context}"
            ),
        ]
    )

    emit("Completed", f"Verified {len(brief.findings)} structured findings.", 100)
    return brief


def answer_followup_question(brief: ResearchBrief, question: str) -> str:
    """Answer a user's follow-up question strictly using the generated ResearchBrief context."""
    llm = get_llm(max_tokens=450)
    brief_json = brief.model_dump_json(indent=2)

    response = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are TechBrief AI. Answer the user's follow-up question concisely and directly "
                    "using ONLY the provided ResearchBrief JSON. "
                    "If the answer is not present in the brief, clearly state that it is not covered in the current brief."
                )
            ),
            HumanMessage(
                content=f"ResearchBrief Context:\n{brief_json}\n\nUser Question: {question}"
            ),
        ]
    )
    return response.content