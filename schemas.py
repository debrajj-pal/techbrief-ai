from typing import List, Literal
from pydantic import BaseModel, Field


class FindingItem(BaseModel):
    name: str = Field(
        description="Short entity, model, feature, or takeaway name (2-5 words)."
    )
    description: str = Field(
        description="Concise 1-sentence factual description based strictly on web context."
    )
    quality_score: int = Field(
        ge=0,
        le=100,
        description="Confidence/quality score from 0 to 100 based on source clarity.",
    )
    status: Literal["Verified", "Partial"] = Field(
        default="Verified",
        description="Mark 'Verified' if clearly supported by search context, else 'Partial'.",
    )


class ResearchBrief(BaseModel):
    topic: str = Field(description="The researched topic title.")
    executive_summary: str = Field(
        description="Sharp 2-4 sentence summary tailored to the selected mode."
    )
    overall_sentiment: Literal["Positive", "Neutral", "Mixed", "Negative"] = Field(
        description="Overall market/news sentiment."
    )
    findings: List[FindingItem] = Field(
        default_factory=list,
        description="4 to 8 structured research findings with quality scores.",
    )
    key_highlights: List[str] = Field(
        default_factory=list,
        description="Concise bullet points of key takeaways.",
    )
    opportunities_or_risks: List[str] = Field(
        default_factory=list,
        description="Key strategic opportunities or risks mentioned.",
    )
    sources: List[str] = Field(
        default_factory=list,
        description="Real publication, company, or website names only.",
    )