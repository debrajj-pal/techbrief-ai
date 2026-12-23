from ddgs import DDGS
from langchain_core.tools import tool


@tool
def web_search(query: str) -> str:
    """
    Search the live web for recent news, facts, and updates on a topic.
    Uses explicit timeout and backend fallback to stay fast and avoid decode errors.
    """
    # Try reliable backends in order if one times out or rate-limits
    for backend in ("duckduckgo", "bing", "lite"):
        try:
            with DDGS(timeout=10) as ddgs:
                results = list(
                    ddgs.text(
                        query,
                        region="us-en",
                        max_results=5,
                        backend=backend,
                    )
                )
            if results:
                formatted = []
                for r in results:
                    title = r.get("title", "")
                    body = r.get("body", "")
                    href = r.get("href", "")
                    formatted.append(f"Title: {title}\nURL: {href}\nSnippet: {body}")
                output = "\n\n".join(formatted)
                return output[:2000]
        except Exception:
            continue

    return "No relevant results found due to temporary search timeout."