"""Web interface. Run with:  streamlit run app.py

Flow:  1. Ask  →  2. Planner makes questions  →  3. You edit them (human-in-the-loop)
       →  4. Agents research in the background (play while you wait)  →  5. Report + chat
"""
import html
import threading
import time
import uuid

import streamlit as st
import streamlit.components.v1 as components
from langgraph.types import Command

from agent import build_graph, db
from agent.chat import answer_question
from agent.export import report_to_pdf
from ui.styles import CSS
from ui.waiting_room import waiting_room_html
from ui.widgets import pipeline_html, thinking_html

st.set_page_config(page_title="Research Agents", page_icon="🔮", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
db.init_db()

ss = st.session_state
ss.setdefault("stage", "input")          # input -> review_plan -> running -> done
if "graph" not in ss:
    ss.graph = build_graph()
ss.setdefault("report_id", None)


def reset():
    for key in ("thread_id", "job", "topic", "mode", "questions", "report_id", "plan_error"):
        ss.pop(key, None)
    ss.stage = "input"


# ======================================================== background worker
def describe(node: str, update: dict, job: dict) -> str | None:
    """Turn an agent's update into a friendly log line."""
    if node == "researcher":
        return f"🌐 Researcher collected {len(update['sources'])} sources so far"
    if node == "summarizer":
        return f"📝 Summarizer made notes for {len(update['findings'])} questions"
    if node == "writer":
        return f"✍️ Writer finished draft #{job['round']}"
    if node == "reviewer":
        if update.get("approved"):
            return "🧐 Reviewer approved the report"
        job["round"] += 1
        return "🧐 Reviewer asked for improvements: " + update.get("feedback", "")[:160]
    if node == "finalize":
        return "✨ Sources list added, report ready!"
    return None


def run_research(graph, config, questions, job):
    """Runs in a separate thread so the page stays responsive (and playable)."""
    try:
        job["current"] = "researcher"
        for event in graph.stream(Command(resume=questions), config, stream_mode="updates"):
            for node, update in event.items():
                line = describe(node, update or {}, job)
                if line:
                    job["log"].append(line)
                job["done_nodes"].add(node)
            nxt = graph.get_state(config).next
            job["current"] = nxt[0] if nxt else None
        state = graph.get_state(config).values
        job["report_id"] = db.save_report(
            state["topic"], state.get("mode", "general"), state["report"],
            state["sources"], state["chunks"],
        )
        job["status"] = "done"
    except Exception as e:
        job["status"] = "error"
        job["error"] = f"{type(e).__name__}: {e}"


# ================================================================== sidebar
with st.sidebar:
    st.markdown("### 🔮 Research Agents")
    if st.button("＋ New research", width="stretch", type="primary"):
        reset()
        st.rerun()
    st.markdown("#### 📚 History")
    reports = db.list_reports()
    if not reports:
        st.caption("Your finished reports will appear here.")
    for r in reports:
        icon = "🩺" if r["mode"] == "medical" else "🌐"
        col1, col2 = st.columns([4, 1])
        label = r["topic"] if len(r["topic"]) < 34 else r["topic"][:32] + "…"
        if col1.button(f"{icon} {label}", key=f"open_{r['id']}", width="stretch",
                       help=r["created_at"].replace("T", " ")):
            ss.stage, ss.report_id = "done", r["id"]
            st.rerun()
        if col2.button("✕", key=f"del_{r['id']}", help="Delete this report"):
            db.delete_report(r["id"])
            if ss.report_id == r["id"]:
                reset()
            st.rerun()


# =================================================================== header
st.markdown(
    '<div class="hero"><div class="orb">🔮</div><h1>Research Agents</h1>'
    '<p>A team of AI agents that plans, searches, writes and fact-checks research for you.</p>'
    '<div class="chips"><span class="chip">🧭 Planner</span><span class="chip">🌐 Researcher</span>'
    '<span class="chip">📝 Summarizer</span><span class="chip">✍️ Writer</span>'
    '<span class="chip">🧐 Reviewer</span></div></div>',
    unsafe_allow_html=True,
)


# ============================================================ 1. ask stage
if ss.stage == "input":
    with st.container(border=True, key="card_ask"):
        st.markdown('<div class="card-title">✨ What should we research?</div>'
                    '<div class="card-sub">Be specific for a better report, e.g. "Latest advances in CRISPR for sickle cell disease".</div>',
                    unsafe_allow_html=True)
        topic = st.text_input("Topic", placeholder="Type a topic…", label_visibility="collapsed")
        mode = st.segmented_control(
            "Mode", ["🌐 General", "🩺 Medical"], default="🌐 General",
            help="Medical mode also searches PubMed research papers.",
        ) or "🌐 General"
        if ss.get("plan_error"):
            st.error(ss.plan_error)
        go = st.button("🧭 Plan my research", type="primary", disabled=not topic.strip())

    if go:
        loader = st.empty()
        loader.markdown(thinking_html("Planner is thinking about the best questions to ask", "🤔"),
                        unsafe_allow_html=True)
        ss.topic = topic.strip()
        ss.mode = "medical" if "Medical" in mode else "general"
        ss.thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": ss.thread_id}}
        try:
            # Runs the planner, then stops at the human_review pause
            for _ in ss.graph.stream({"topic": ss.topic, "mode": ss.mode},
                                     config, stream_mode="updates"):
                pass
            ss.questions = ss.graph.get_state(config).values["sub_questions"]
            ss.stage = "review_plan"
            ss.pop("plan_error", None)
        except Exception as e:
            ss.plan_error = f"The planner hit a problem: {type(e).__name__}: {e}"
        loader.empty()
        st.rerun()


# ================================================= 2. human-in-the-loop stage
elif ss.stage == "review_plan":
    with st.container(border=True, key="card_plan"):
        badge = "🩺 Medical" if ss.mode == "medical" else "🌐 General"
        st.markdown(f'<div class="report-head"><div class="card-title">🧭 Here\'s the research plan</div>'
                    f'<span class="badge">{badge}</span></div>'
                    f'<div class="card-sub">Topic: <b>{html.escape(ss.topic)}</b>. Edit, delete or add questions, then start. '
                    'You are in control of what the agents research.</div>', unsafe_allow_html=True)
        edited = st.data_editor(
            [{"Question": q} for q in ss.questions],
            num_rows="dynamic", width="stretch", hide_index=True, key="plan_editor",
            column_config={"Question": st.column_config.TextColumn("Research questions", width="large")},
        )
        c1, c2, _ = st.columns([1.2, 1, 3])
        start = c1.button("🚀 Start research", type="primary", width="stretch")
        if c2.button("✖ Cancel", width="stretch"):
            reset()
            st.rerun()

    if start:
        questions = [row["Question"].strip() for row in edited if row.get("Question") and row["Question"].strip()]
        if not questions:
            st.warning("Add at least one question.")
        else:
            job = {"status": "running", "log": [f"🧭 Plan approved with {len(questions)} questions"],
                   "done_nodes": set(), "current": "researcher", "round": 1, "started": time.time()}
            ss.job = job
            config = {"configurable": {"thread_id": ss.thread_id}}
            threading.Thread(target=run_research, args=(ss.graph, config, questions, job), daemon=True).start()
            ss.stage = "running"
            st.rerun()


# ======================================================== 3. research stage
elif ss.stage == "running":
    job = ss.job

    @st.fragment(run_every=1.5)
    def live_progress():
        # Only this part refreshes every 1.5s, so the game below is never reset.
        st.markdown(pipeline_html(job), unsafe_allow_html=True)
        if job["status"] == "done":
            ss.stage, ss.report_id = "done", job["report_id"]
            ss.just_finished = True
            st.rerun(scope="app")
        elif job["status"] == "error":
            ss.stage = "error"
            st.rerun(scope="app")

    live_progress()
    st.write("")
    components.html(waiting_room_html(), height=575, scrolling=True)


# ============================================================ error stage
elif ss.stage == "error":
    with st.container(border=True, key="card_error"):
        st.markdown('<div class="card-title">😵 Something went wrong</div>', unsafe_allow_html=True)
        err = ss.job.get("error", "Unknown error")
        st.code(err, language=None)
        if "429" in err or "quota" in err.lower() or "rate" in err.lower():
            st.info("The free AI plan has a limit on requests per minute. Wait a minute and try again.")
        if st.button("↺ Start over", type="primary"):
            reset()
            st.rerun()


# ============================================================ 4. report stage
elif ss.stage == "done":
    report = db.get_report(ss.report_id)
    if ss.pop("just_finished", False):
        st.toast("Your report is ready!", icon="✨")
    if not report:
        reset()
        st.rerun()

    badge = "🩺 Medical" if report["mode"] == "medical" else "🌐 General"
    kinds = [s.get("kind", "web") for s in report["sources"]]
    counts = " · ".join(f"{n} {label}" for n, label in [
        (kinds.count("web"), "🌐 web"), (kinds.count("paper"), "📑 papers")] if n)

    with st.container(border=True, key="card_report"):
        st.markdown(f'<div class="report-head"><span class="badge">{badge}</span>'
                    f'<span class="badge">🕒 {report["created_at"].replace("T", " ")}</span>'
                    f'<span class="badge">{counts}</span></div>', unsafe_allow_html=True)
        st.markdown(report["report"])
        safe_name = "".join(ch if ch.isalnum() else "_" for ch in report["topic"])[:40].strip("_") or "report"
        c1, c2, c3, _ = st.columns([1.1, 1, 1, 1.6])
        try:
            pdf_bytes = report_to_pdf(report["report"], report["topic"], report["created_at"])
            c1.download_button("📄 Download PDF", pdf_bytes, file_name=f"{safe_name}.pdf",
                               mime="application/pdf", type="primary", width="stretch")
        except Exception as e:
            c1.caption(f"PDF export failed: {e}")
        c2.download_button("⬇ Markdown", report["report"], file_name=f"{safe_name}.md", width="stretch")
        if c3.button("＋ New research", width="stretch"):
            reset()
            st.rerun()

    # ---- 5. chat with the report (RAG) ----
    with st.container(border=True, key="card_chat"):
        st.markdown('<div class="card-title">💬 Ask about this report</div>'
                    '<div class="card-sub">Answers come only from this report and its sources, with citations.</div>',
                    unsafe_allow_html=True)
        history = db.get_messages(report["id"])
        for m in history:
            with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🔮"):
                st.markdown(m["content"])
        if not history:
            st.caption("Try: “Explain the main findings simply” or “What are the risks mentioned?”")

    question = st.chat_input("Ask a follow-up question…")
    if question:
        db.add_message(report["id"], "user", question)
        with st.container(border=True, key="card_chat_wait"):
            with st.chat_message("user", avatar="🧑"):
                st.markdown(question)
            loader = st.empty()
            loader.markdown(thinking_html("Thinking", "🤔"), unsafe_allow_html=True)
            try:
                answer = answer_question(question, report["report"], report["chunks"], history)
            except Exception as e:
                answer = f"Sorry, I couldn't answer that ({type(e).__name__}: {e})."
            loader.empty()
        db.add_message(report["id"], "assistant", answer)
        st.rerun()
