"""The shared memory that every agent reads from and writes to."""
from typing import Literal, TypedDict

from pydantic import BaseModel, Field


class Source(TypedDict):
    id: int
    title: str
    url: str
    kind: Literal["web", "paper"]


class Finding(TypedDict):
    question: str
    evidence: str        # raw text gathered by the researcher
    summary: str         # filled in by the summarizer
    source_ids: list[int]


class Chunk(TypedDict):
    source_id: int
    text: str


class ResearchState(TypedDict, total=False):
    # inputs
    topic: str
    mode: Literal["general", "medical"]
    # working memory
    sub_questions: list[str]
    findings: list[Finding]
    sources: list[Source]
    chunks: list[Chunk]        # every piece of evidence, kept for "chat with report"
    draft: str
    feedback: str
    revisions: int
    approved: bool
    # output
    report: str


# ---- Structured outputs the LLM must return ----

class Plan(BaseModel):
    sub_questions: list[str] = Field(
        description="3 to 5 focused, searchable questions that together cover the topic"
    )


class Review(BaseModel):
    approved: bool = Field(description="True if the report is accurate, complete and well cited")
    feedback: str = Field(description="Specific changes the writer should make")
    missing_questions: list[str] = Field(
        default_factory=list,
        description="New questions to research if important information is missing (max 2)",
    )
