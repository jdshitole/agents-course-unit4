"""Unit 4 (HF Agents Course) runner: fetch questions, answer with a smolagents agent, optionally submit.

  python run.py                # answer all questions -> answers.json (resumable)
  python run.py --submit       # submit answers.json to the scoring API

Env: MODEL_ID (litellm id, e.g. "gpt-4o", "anthropic/claude-sonnet-4-5", "gemini/gemini-2.0-flash"),
     the matching provider key (OPENAI_API_KEY / ANTHROPIC_API_KEY / GEMINI_API_KEY),
     HF_USERNAME, AGENT_CODE_URL (your public repo URL, only needed for --submit).
"""
import json, os, re, sys, pathlib
import requests

API = "https://agents-course-unit4-scoring.hf.space"
OUT = pathlib.Path("answers.json")
FILES = pathlib.Path("files")


def clean(a) -> str:
    a = str(a).strip()
    return re.sub(r"^\s*final answer\s*:\s*", "", a, flags=re.I).strip()


def solve():
    from smolagents import CodeAgent, DuckDuckGoSearchTool, LiteLLMModel, VisitWebpageTool

    agent = CodeAgent(
        tools=[DuckDuckGoSearchTool(), VisitWebpageTool(max_output_length=8000)],
        model=LiteLLMModel(model_id=os.environ["MODEL_ID"], max_tokens=800, **({"reasoning_effort": os.environ["REASONING_EFFORT"]} if os.environ.get("REASONING_EFFORT") else {})),
        additional_authorized_imports=["pandas", "numpy", "openpyxl", "requests", "bs4", "re", "json", "csv"],
        max_steps=12,
    )
    qs = requests.get(f"{API}/questions", timeout=60).json()
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    FILES.mkdir(exist_ok=True)
    for q in qs:
        tid = q["task_id"]
        if done.get(tid):
            continue
        prompt = q["question"]
        if q.get("file_name"):
            p = FILES / f"{tid}_{q['file_name']}"
            p.write_bytes(requests.get(f"{API}/files/{tid}", timeout=60).content)
            prompt += f"\n\nAttached file saved at: {p.resolve()}"
        prompt += (
            "\n\nReply with ONLY the final answer: no explanation, no 'FINAL ANSWER' prefix, "
            "no units unless asked, no trailing period. Numbers without thousands separators. Think briefly, then put your code inside <code> and </code> tags."
        )
        try:
            done[tid] = clean(agent.run(prompt))
        except Exception as e:  # keep going; a failed question just scores 0
            print("FAILED", tid, e)
            continue
        OUT.write_text(json.dumps(done, indent=1))
        print(tid, "->", done[tid])


def submit():
    done = json.loads(OUT.read_text())
    body = {
        "username": os.environ["HF_USERNAME"],
        "agent_code": os.environ["AGENT_CODE_URL"],
        "answers": [{"task_id": k, "submitted_answer": v} for k, v in done.items()],
    }
    r = requests.post(f"{API}/submit", json=body, timeout=120)
    print(r.status_code, r.text)


if __name__ == "__main__":
    submit() if "--submit" in sys.argv else solve()
