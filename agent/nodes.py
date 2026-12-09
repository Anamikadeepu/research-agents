"""The agents. Each one is a function that takes the state and returns updates."""
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt

from .llm import get_llm
from .state import Plan, ResearchState, Review
from .tools import fetch_page_text, pubmed_search, web_search

MAX_REVISIONS = 2
MAX_QUESTIONS = 8

MEDICAL_NOTE = (
    "This is a MEDICAL topic. Prefer evidence from research papers (PubMed) over websites, "
    "mention study type or size when the evidence gives it, and never give personal medical advice."
)


def _text(response) -> str:
    """Get plain text from a model reply (some models return a list of parts)."""
    content = response.content
    if isinstance(content, list):
        content = "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
    return content.strip()


def _is_medical(state: ResearchState) -> bool:
    return state.get("mode") == "medical"


# 1. PLANNER -----------------------------------------------------------------
def planner(state: ResearchState) -> dict:
    llm = get_llm(temperature=0.2).with_structured_output(Plan)
    extra = ""
    if _is_medical(state):
        extra += " Phrase questions the way medical literature would describe them."
    plan = llm.invoke([
        SystemMessage(content=(
            "You are a research planner. Break the user's topic into 3-5 specific "
            "questions that can each be answered with a web search. Cover definitions, "
            "current state, key numbers, pros/cons and future outlook where relevant." + extra
        )),
        HumanMessage(content=f"Topic: {state['topic']}"),
    ])
    return {
        "sub_questions": plan.sub_questions[:5],
        "findings": [],
        "sources": [],
        "chunks": [],
        "revisions": 0,
    }


# 2. HUMAN REVIEW: pause so the user can edit the plan ------------------------
def human_review(state: ResearchState) -> dict:
    # interrupt() pauses the whole graph here. The app shows the questions,
    # and resumes with Command(resume=<edited list>), which becomes the return value.
    edited = interrupt({"sub_questions": state["sub_questions"]})
    questions = [q.strip() for q in (edited or []) if q and q.strip()]
    return {"sub_questions": (questions or state["sub_questions"])[:MAX_QUESTIONS]}


# 3. RESEARCHER (uses tools, no LLM needed) -----------------------------------
def researcher(state: ResearchState) -> dict:
    findings = list(state.get("findings", []))
    sources = list(state.get("sources", []))
    chunks = list(state.get("chunks", []))
    key_to_id = {(s["url"] or s["title"]): s["id"] for s in sources}
    done = {f["question"] for f in findings}
    medical = _is_medical(state)

    def add_source(title: str, url: str, kind: str) -> int:
        key = url or title
        if key not in key_to_id:
            key_to_id[key] = len(sources) + 1
            sources.append({"id": key_to_id[key], "title": title, "url": url, "kind": kind})
        return key_to_id[key]

    for question in state["sub_questions"]:
        if question in done:
            continue
        evidence, ids = [], []

        def record(sid: int, label: str, text: str):
            ids.append(sid)
            evidence.append(f"[{sid}] {label}\n{text}")
            chunks.append({"source_id": sid, "text": text})

        # a) Research papers (medical mode only)
        if medical:
            for paper in pubmed_search(question, max_results=3):
                label = f"{paper['title']} ({paper['journal']}, {paper['year']})"
                sid = add_source(label, paper["url"], "paper")
                record(sid, "Research paper: " + label, paper["snippet"])

        # b) The web
        for i, result in enumerate(web_search(question, max_results=2 if medical else 4)):
            sid = add_source(result["title"], result["url"], "web")
            body = fetch_page_text(result["url"]) if i < 2 else ""
            record(sid, result["title"], body or result["snippet"])

        findings.append({
            "question": question,
            "evidence": "\n\n".join(evidence) or "No results found.",
            "summary": "",
            "source_ids": ids,
        })

    return {"findings": findings, "sources": sources, "chunks": chunks}


# 4. SUMMARIZER ----------------------------------------------------------------
def summarizer(state: ResearchState) -> dict:
    llm = get_llm(temperature=0.1)
    note = (" " + MEDICAL_NOTE) if _is_medical(state) else ""
    findings = []
    for f in state["findings"]:
        if not f["summary"]:
            reply = llm.invoke([
                SystemMessage(content=(
                    "Summarize the evidence below to answer the question in 5-8 bullet points. "
                    "Only use facts from the evidence. After each fact, cite its source number "
                    "like [3]. If the evidence is weak, say so." + note
                )),
                HumanMessage(content=f"Question: {f['question']}\n\nEvidence:\n{f['evidence']}"),
            ])
            f = {**f, "summary": _text(reply)}
        findings.append(f)
    return {"findings": findings}


# 5. WRITER --------------------------------------------------------------------
def writer(state: ResearchState) -> dict:
    llm = get_llm(temperature=0.4)
    notes = "\n\n".join(f"### {f['question']}\n{f['summary']}" for f in state["findings"])
    feedback = state.get("feedback", "")
    revision_note = (
        f"\n\nThis is a revision. Fix these reviewer comments:\n{feedback}\n\n"
        f"Previous draft:\n{state.get('draft', '')}"
        if feedback else ""
    )
    medical = (
        " " + MEDICAL_NOTE + " End with a one-line italic note that the report is for "
        "information only and is not medical advice."
        if _is_medical(state) else ""
    )
    reply = llm.invoke([
        SystemMessage(content=(
            "You are a research writer. Write a clear markdown report on the topic using ONLY "
            "the research notes. Structure: # Title, ## Summary (3-4 lines), then sections with "
            "## headings, then ## Conclusion. Keep every citation like [2] from the notes. "
            "Do NOT write a sources list and do NOT invent facts or URLs." + medical
        )),
        HumanMessage(content=f"Topic: {state['topic']}\n\nResearch notes:\n{notes}{revision_note}"),
    ])
    return {"draft": _text(reply)}


# 6. REVIEWER ------------------------------------------------------------------
def reviewer(state: ResearchState) -> dict:
    revisions = state.get("revisions", 0)
    if revisions >= MAX_REVISIONS:
        return {"approved": True, "feedback": ""}

    llm = get_llm(temperature=0).with_structured_output(Review)
    review = llm.invoke([
        SystemMessage(content=(
            "You are a strict editor. Check the draft against the topic: is it accurate, "
            "complete, well organised and are claims cited with [n]? Approve if it is good "
            "enough to publish. Only list missing_questions for important gaps."
        )),
        HumanMessage(content=f"Topic: {state['topic']}\n\nDraft:\n{state['draft']}"),
    ])
    update = {
        "approved": review.approved,
        "feedback": review.feedback,
        "revisions": revisions + 1,
    }
    if not review.approved and review.missing_questions:
        update["sub_questions"] = state["sub_questions"] + review.missing_questions[:2]
    return update


# 7. FINALIZE (adds the real sources list, so references are never made up) ---
ICONS = {"web": "🌐", "paper": "📑"}


def finalize(state: ResearchState) -> dict:
    lines = []
    for s in state["sources"]:
        icon = ICONS.get(s.get("kind", "web"), "🌐")
        title = s["title"] or s["url"]
        lines.append(f"{s['id']}. {icon} [{title}]({s['url']})" if s["url"] else f"{s['id']}. {icon} {title}")
    report = state["draft"] + "\n\n## Sources\n" + "\n".join(lines)
    return {"report": report}


# ROUTER: decides where to go after the reviewer ------------------------------
def route_after_review(state: ResearchState) -> str:
    if state.get("approved"):
        return "finalize"
    researched = {f["question"] for f in state["findings"]}
    if any(q not in researched for q in state["sub_questions"]):
        return "researcher"   # gaps found -> research more
    return "writer"           # just rewrite
