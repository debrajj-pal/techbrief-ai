import os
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


def get_llm(max_tokens: int = 800) -> ChatGroq:
    """Initialize ChatGroq with deterministic settings."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Please check your .env file.")

    return ChatGroq(
        model="qwen/qwen3.8-27b",
        api_key=api_key,
        temperature=0,
        max_tokens=max_tokens,
    )


def run_research_agent(
    topic: str, mode: str = "Quick Snapshot (Executive)"
) -> ResearchBrief:
    """
    Two-stage research agent:
    1. Decides search queries and fetches live web context using the web_search tool.
    2. Converts gathered context into a validated Pydantic ResearchBrief tailored to the selected mode.
    """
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

    if ai_response.tool_calls:
        for tool_call in ai_response.tool_calls:
            if tool_call["name"] == "web_search":
                query = tool_call["args"].get("query", topic)
                search_result = web_search.invoke(query)
                gathered_notes.append(f"Query: {query}\nResult:\n{search_result}")
    else:
        search_result = web_search.invoke(f"{topic} latest news 2026")
        gathered_notes.append(search_result)

    combined_context = "\n\n---\n\n".join(gathered_notes)
    combined_context = combined_context[:3500]

    tone_instruction = MODE_INSTRUCTIONS.get(
        mode, MODE_INSTRUCTIONS["Quick Snapshot (Executive)"]
    )

    structured_llm = get_llm(max_tokens=750).with_structured_output(ResearchBrief)

    brief = structured_llm.invoke(
        [
            SystemMessage(
                content=(
                    "Extract a sharp, factual research brief strictly from the provided web search context. "
                    "Do not invent facts or sources that are not present in the context. "
                    "For the sources field, include only real publication, company, or website names—never include raw search query strings like 'Web search context: ...'. "
                    f"Angle & Depth: {tone_instruction}"
                )
            ),
            HumanMessage(
                content=f"Topic: {topic}\n\nWeb Search Context:\n{combined_context}"
            ),
        ]
    )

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


if __name__ == "__main__":
    sample_topic = "OpenAI vs Groq inference speed"
    print(f"Researching: {sample_topic}...\n")
    result = run_research_agent(sample_topic, mode="Deep Technical Dive")
    print(result.model_dump_json(indent=2))