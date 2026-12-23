from typing import List, Literal
from pydantic import BaseModel, Field


class ResearchBrief(BaseModel):
    topic: str = Field(description="The exact topic or company researched.")
    executive_summary: str = Field(
        description="A crisp 2-3 sentence overview of the latest findings."
    )
    key_highlights: List[str] = Field(
        description="3 to 5 bullet-point facts or recent developments."
    )
    opportunities_or_risks: List[str] = Field(
        description="2 to 3 notable opportunities, challenges, or risks."
    )
    overall_sentiment: Literal["Positive", "Neutral", "Mixed", "Negative"] = Field(
        description="Overall market or news sentiment based on the findings."
    )
    sources: List[str] = Field(
        description="Source names or URLs referenced from the search results."
    )