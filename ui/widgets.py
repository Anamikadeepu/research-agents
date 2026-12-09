"""Small HTML pieces: the animated thinking loader and the live agent pipeline."""
import html
import time

AGENTS = [
    ("researcher", "🌐", "Researcher"),
    ("summarizer", "📝", "Summarizer"),
    ("writer", "✍️", "Writer"),
    ("reviewer", "🧐", "Reviewer"),
    ("finalize", "✨", "Finisher"),
]

HEADLINES = {
    "researcher": ("🔎", "Searching the web and papers"),
    "summarizer": ("🤔", "Reading and taking notes"),
    "writer": ("✍️", "Writing your report"),
    "reviewer": ("🧐", "Double-checking the facts"),
    "finalize": ("✨", "Adding the final touches"),
}


def thinking_html(text: str, emoji: str = "🤔") -> str:
    return (f'<div class="thinking"><span class="emoji">{emoji}</span>'
            f'<span>{html.escape(text)}</span>'
            f'<span class="dots"><i></i><i></i><i></i></span></div>')


def pipeline_html(job: dict) -> str:
    current = job.get("current")
    done = job.get("done_nodes", set())
    elapsed = int(time.time() - job["started"])
    mins, secs = divmod(elapsed, 60)

    emoji, headline = HEADLINES.get(current, ("🤔", "Agents are thinking"))
    rnd = job.get("round", 1)
    round_badge = f'<span class="round">Round {rnd}</span>' if rnd > 1 else ""

    chips = []
    for i, (key, icon, name) in enumerate(AGENTS):
        if key == current:
            cls, status = "active", "🤔 running…"
        elif key in done:
            cls, status = "done", "✓ done"
        else:
            cls, status = "wait", "waiting"
        if i:
            chips.append('<span class="arrow">➜</span>')
        chips.append(f'<div class="agent {cls}"><span class="ic">{icon}</span>'
                     f'<div class="nm">{name}</div><div class="st">{status}</div></div>')

    log = "".join(f"<div>{html.escape(line)}</div>" for line in job.get("log", [])[-5:])

    return (
        '<div class="pipe">'
        f'<div class="pipe-head"><span class="emoji">{emoji}</span><span>{headline}</span>'
        f'<span class="dots"><i></i><i></i><i></i></span>{round_badge}'
        f'<span class="timer">⏱ {mins}:{secs:02d}</span></div>'
        f'<div class="pipe-row">{"".join(chips)}</div>'
        f'<div class="log">{log}</div>'
        '</div>'
    )
