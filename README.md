# 🔮 Research Agents: a Multi-Agent AI Research Assistant

Give it any topic. A team of AI agents plans the research, lets you approve the plan, searches the web and research papers, writes a cited report, and fact-checks it. Then you can chat with the report.

Built with **LangGraph**, **Python**, **Streamlit**, **SQLite** and a free LLM (Gemini or Groq).

## Features

| Feature | What it does |
|---|---|
| 🤖 **Multi-agent workflow** | Planner, Researcher, Summarizer, Writer and Reviewer agents, connected with LangGraph |
| 🧭 **Human-in-the-loop** | The graph pauses after planning (LangGraph `interrupt`) so you can edit, add or delete questions |
| 🩺 **Medical mode** | Also searches **PubMed** research papers and adds medical safety rules to the prompts |
| 🔁 **Self-review loop** | The reviewer can send work back for more research or a rewrite (max 2 rounds) |
| 🔗 **No made-up references** | The sources list is built from real search results, never written by the AI |
| 📚 **History** | Every report and chat is saved in **SQLite**, and can be reopened or deleted from the sidebar |
| 📄 **PDF export** | Download any report as a formatted PDF with clickable sources |
| 💬 **Chat with your report** | **RAG**: finds the most relevant source passages (BM25 ranking) and answers with citations |
| 🎴 **Waiting room** | Memory-match game + "Did you know?" cards while agents work (the research runs in a background thread) |
| 🎨 **Design** | Violet dark theme, glass cards, a live animated agent pipeline |

## How it works

```
planner → human_review ⏸ → researcher → summarizer → writer → reviewer ──approved──→ finalize
                              ↑                          ↑         │
                              └──── missing info ────────┼─────────┤
                                                         └─ rewrite┘
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate              # Windows   (Mac/Linux: source venv/bin/activate)
python -m pip install -r requirements.txt
copy .env.example .env             # Windows   (Mac/Linux: cp)
# open .env and paste your free API key
```

Free keys: Gemini: https://aistudio.google.com/app/apikey · Groq: https://console.groq.com/keys

If you get a "model not found" error, check the provider's site for a current model name and update `GEMINI_MODEL` / `GROQ_MODEL` in `.env`.

## Run

```bash
streamlit run app.py                         # web app
python main.py "AI in healthcare"            # command line
python main.py "CRISPR therapy" --medical    # command line, medical mode
```

## Project structure

```
agent/
  state.py      shared state + structured-output schemas
  nodes.py      the agents (planner, human_review, researcher, summarizer, writer, reviewer, finalize)
  graph.py      LangGraph workflow with checkpointer (enables pause/resume)
  tools.py      web search, page reading, PubMed search
  retrieval.py  BM25 search used by the chat
  chat.py       chat with report (RAG)
  export.py     markdown report -> PDF
  db.py         SQLite history
  llm.py        choose Gemini or Groq
ui/
  styles.py       violet theme + animations
  widgets.py      animated agent pipeline
  waiting_room.py memory match game + fact cards
.streamlit/config.toml   theme settings
app.py          Streamlit app
main.py         command-line version
```

## Ideas for next steps

- Run researchers in parallel with LangGraph's `Send` API
- Evaluate report quality across models (Gemini vs Groq)
- Deploy on Streamlit Community Cloud
