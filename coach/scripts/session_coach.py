#!/usr/bin/env python3
"""Session coaching for the AI Fluency Coach plugin.

  on <session_id> [data_dir]   /coach-on: turn coaching on for this session
  off <session_id> [data_dir]  /coach-off: turn it off
  start                        UserPromptSubmit hook (runs in the background):
                               grade the prompt with a separate Claude call
  display                      MessageDisplay hook: add the score to the bottom
                               of Claude's answer on screen (Claude never sees it)
  show                         Stop hook: backup notice if the score wasn't shown

Everything is stored in the plugin's private data folder on this computer
(learning-log.jsonl and sessions/), never in the repository.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

GRADER_MODEL = "sonnet"
CONTEXT_PROMPTS = 3      # earlier prompts the grader sees as background
WAIT_SECONDS = 50        # how long the Stop hook waits for a score
SHORT_REPLY_WORDS = 3    # replies this short are never graded
GRADE_SECONDS = 130     # total time for grading, retry included (hook limit is 150)
DISPLAY_WAIT = 30        # how long the end of Claude's answer waits for a score
CHILD_FLAG = "AI_FLUENCY_COACH_GRADER"  # set while the grader runs, so its own hooks skip

NAMES = {
    "goal": "Goal", "context": "Context", "output": "Output",
    "approach": "Approach", "working_style": "Working style",
    "checking": "Checking", "follow_up": "Follow-up",
}


def data_dir(arg=None):
    d = arg or os.environ.get("CLAUDE_PLUGIN_DATA") or str(
        Path.home() / ".claude" / "plugins" / "data" / "ai-fluency-coach")
    p = Path(d)
    p.mkdir(parents=True, exist_ok=True)
    return p


def session_dir(base, sid):
    p = base / "sessions" / sid
    p.mkdir(parents=True, exist_ok=True)
    return p


def plugin_root():
    return Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)


def find_claude():
    found = shutil.which("claude")
    if found:
        return found
    for c in ("~/.local/bin/claude", "~/.claude/local/claude",
              "/opt/homebrew/bin/claude", "/usr/local/bin/claude"):
        c = os.path.expanduser(c)
        if os.path.exists(c):
            return c
    return None


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return default


def write_json(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj))
    tmp.replace(path)


def toggle(on, sid, arg_dir):
    flag = session_dir(data_dir(arg_dir), sid) / "on"
    if on:
        flag.write_text(datetime.now(timezone.utc).isoformat())
        print("Session coaching is ON.")
    else:
        flag.unlink(missing_ok=True)
        print("Session coaching is OFF.")


def skip_prompt(prompt):
    p = prompt.strip()
    # Commands like /prompt-review, and messages that aren't typed by Bella
    # (for example a background helper reporting back) aren't graded.
    return not p or p.startswith("/") or p.startswith("<")


def start():
    if os.environ.get(CHILD_FLAG):
        return
    event = json.load(sys.stdin)
    sid = event.get("session_id", "")
    prompt = event.get("prompt", "")
    base = data_dir()
    sdir = session_dir(base, sid)
    # "/coach-on <prompt>" turns coaching on and grades the prompt after it.
    # This hook can run before /coach-on has flipped the switch, so set it here too.
    for cmd in ("/ai-fluency-coach:coach-on", "/coach-on"):
        if prompt.strip().startswith(cmd):
            prompt = prompt.strip()[len(cmd):].strip()
            (sdir / "on").write_text(datetime.now(timezone.utc).isoformat())
            break
    if not (sdir / "on").exists() or skip_prompt(prompt):
        return

    history = sdir / "prompts.jsonl"
    earlier = []
    if history.exists():
        earlier = [json.loads(l)["prompt"] for l in history.read_text().splitlines() if l.strip()]

    job_id = str(time.time())
    write_json(sdir / "pending.json", {"id": job_id, "shown": False})

    # Very short replies ("ok", "next", "thanks") aren't graded at all.
    if len(prompt.split()) <= SHORT_REPLY_WORDS:
        write_json(result_path(sdir, job_id), {"id": job_id, "skipped": True})
        return

    root = plugin_root()
    rubric = (root / "skills" / "coach" / "rubric.md").read_text()
    instructions = (root / "scripts" / "session_grader_instructions.md").read_text()
    context = "\n\n".join(f"Earlier prompt {i + 1}:\n{p}" for i, p in
                          enumerate(earlier[-CONTEXT_PROMPTS:])) or "(none)"
    # The prompt is wrapped in tags so the grader treats it as text to judge,
    # not as instructions (see session_grader_instructions.md).
    task = (f"# Rubric\n\n{rubric}\n\n# Earlier prompts (background only)\n\n"
            f"<earlier_prompts>\n{context}\n</earlier_prompts>"
            f"\n\n# Prompt to grade\n\n<prompt_to_grade>\n{prompt}\n</prompt_to_grade>\n")

    result = {"id": job_id}
    claude = find_claude()
    if not claude:
        result["error"] = "Couldn't find the claude command."
    else:
        # Start the grader like a normal Terminal run, using my own Claude Code
        # sign-in: drop the settings the Claude app passes to programs it
        # starts, because those programs can't use the app's sign-in.
        env = {k: v for k, v in os.environ.items()
               if "CLAUDE" not in k and "ANTHROPIC" not in k}
        env[CHILD_FLAG] = "1"
        # Try twice if the grader's reply has no score, as long as there's time
        # left before the hook's 150-second limit.
        deadline = time.time() + GRADE_SECONDS
        for attempt in range(2):
            try:
                out = subprocess.run(
                    [claude, "-p", "--model", GRADER_MODEL, "--tools", "",
                     "--no-session-persistence", "--system-prompt", instructions, task],
                    cwd=base, env=env, capture_output=True, text=True,
                    timeout=max(1, deadline - time.time()))
                text = out.stdout
                if "{" not in text:
                    detail = (out.stderr or text or f"exit code {out.returncode}").strip()
                    raise ValueError(" ".join(detail.split())[:200])
                graded = json.loads(text[text.index("{"):text.rindex("}") + 1])
                # Sometimes the grader tucks the totals inside "scores"; move them out.
                if isinstance(graded, dict) and graded.get("skip") is True:
                    # The grader decided this is a casual reply, not a prompt to score.
                    result.pop("error", None)
                    result["skipped"] = True
                    break
                inner = graded.get("scores") if isinstance(graded, dict) else None
                if isinstance(inner, dict) and "overall" not in graded:
                    for key in ("overall", "level", "weakest", "tip", "privacy"):
                        if key in inner:
                            graded[key] = inner.pop(key)
                if not isinstance(graded, dict) or not isinstance(graded.get("overall"), (int, float)):
                    raise ValueError("the grader's reply had no score")
                result.pop("error", None)
                result.update(graded)
                break
            except subprocess.TimeoutExpired:
                result["error"] = "Grading failed: the grader took too long"
                break
            except Exception as e:  # keep the session working even if grading fails
                result["error"] = f"Grading failed: {type(e).__name__}: {e}"[:300]
                if deadline - time.time() < 20:
                    break

    write_json(result_path(sdir, job_id), result)
    if result.get("skipped"):
        return  # casual replies stay out of the history and the learning log

    # Keep this prompt as background for grading the next ones, unless it may
    # hold private details. If grading failed we can't tell, so hide it too.
    if "error" in result:
        kept = "(prompt not kept: grading failed)"
    elif result.get("privacy"):
        kept = "(prompt not kept: it contained private details)"
    else:
        kept = prompt
    with history.open("a") as f:
        f.write(json.dumps({"prompt": kept}) + "\n")

    # The learning log keeps scores only, never the prompt's text.
    if "error" not in result:
        entry = {"time": datetime.now(timezone.utc).isoformat(), "session": sid,
                 "grader_model": GRADER_MODEL}
        entry.update({k: result.get(k) for k in
                      ("overall", "level", "scores", "weakest", "tip", "privacy")})
        with (base / "learning-log.jsonl").open("a") as f:
            f.write(json.dumps(entry) + "\n")


def score_line(r):
    if r.get("skipped"):
        return "Coach: casual reply, not scored"
    if "error" in r:
        return f"Coach: no score this time ({r['error']})"
    applied = [v for v in (r.get("scores") or {}).values() if v is not None]
    line = f"Prompt: {r.get('overall')}/5 · {r.get('level')}"
    if len(applied) < 3:
        line += f" (based on {len(applied)} areas)"
    weakest = r.get("weakest")
    if weakest:
        line += f" · weakest: {NAMES.get(weakest, weakest)}"
    if r.get("privacy"):
        line = "⚠ Possible private data in this prompt. " + line
    return line + " · /prompt-review for details"


def result_path(sdir, job_id):
    # One result file per prompt, so a slow older grade can't overwrite a newer one.
    return sdir / f"result-{job_id}.json"


def wait_for_result(sdir, pending, seconds):
    deadline = time.time() + seconds
    while time.time() < deadline:
        r = read_json(result_path(sdir, pending["id"]))
        if r and r.get("id") == pending["id"]:
            return r
        time.sleep(1)
    return None


def claim(sdir, pending):
    """Return True only for the first hook that shows this prompt's score.

    The answer display and the Stop notice can both be waiting for the same
    score. Creating this file can only succeed once, so the score never shows twice.
    """
    try:
        fd = os.open(sdir / f"shown-{pending['id']}", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except FileExistsError:
        return False
    pending["shown"] = True
    write_json(sdir / "pending.json", pending)
    return True


def display():
    """Add the score line under Claude's answer, on screen only.

    Runs for each piece of Claude's answer as it appears. Only the last piece
    of a message waits for the score. If the score isn't ready in time, the
    Stop hook shows it as a notice instead.
    """
    if os.environ.get(CHILD_FLAG):
        return
    event = json.load(sys.stdin)
    if not event.get("final"):
        return
    sdir = data_dir() / "sessions" / event.get("session_id", "")
    pending = read_json(sdir / "pending.json")
    if not pending or pending.get("shown"):
        return
    result = wait_for_result(sdir, pending, DISPLAY_WAIT)
    if not result or not claim(sdir, pending):
        return
    text = event.get("delta", "")
    if text and not text.endswith("\n"):
        text += "\n"
    text += "\n---\n\n" + score_line(result) + "\n"
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "MessageDisplay", "displayContent": text}}))


def show():
    if os.environ.get(CHILD_FLAG):
        return
    event = json.load(sys.stdin)
    sdir = data_dir() / "sessions" / event.get("session_id", "")
    pending = read_json(sdir / "pending.json")
    if not pending or pending.get("shown"):
        return
    result = wait_for_result(sdir, pending, WAIT_SECONDS)
    if not claim(sdir, pending):
        return
    msg = score_line(result) if result else \
        "Coach: score still working; it will be saved to your learning log."
    print(json.dumps({"systemMessage": msg}))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in ("on", "off"):
        toggle(cmd == "on", sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "start":
        start()
    elif cmd == "display":
        display()
    elif cmd == "show":
        show()
