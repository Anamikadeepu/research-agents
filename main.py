"""Command-line version. Run with:  python main.py "your topic"  [--medical]"""
import sys
import uuid

from langgraph.types import Command

from agent import build_graph


def main():
    args = [a for a in sys.argv[1:] if a != "--medical"]
    mode = "medical" if "--medical" in sys.argv else "general"
    topic = " ".join(args) or input("Topic to research: ")

    graph = build_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    # Step 1: planner runs, then the graph pauses for you to review the questions
    for _ in graph.stream({"topic": topic, "mode": mode}, config, stream_mode="updates"):
        pass
    questions = graph.get_state(config).values["sub_questions"]
    print("\nResearch plan:")
    for i, q in enumerate(questions, 1):
        print(f"  {i}. {q}")
    extra = input("\nPress Enter to accept, or type extra questions separated by ';' : ").strip()
    if extra:
        questions += [q.strip() for q in extra.split(";") if q.strip()]

    # Step 2: resume the graph with the approved questions
    for event in graph.stream(Command(resume=questions), config, stream_mode="updates"):
        for node in event:
            print(f"[done] {node}")

    report = graph.get_state(config).values["report"]
    with open("report.md", "w", encoding="utf-8") as f:
        f.write(report)
    print("\n" + report + "\n\nSaved to report.md")


if __name__ == "__main__":
    main()
