# Hooks

Session coaching (`/coach-on`, `/coach-off`). Hooks run automatically at set
moments, so the coach scores every prompt even in a long chat.

- **When I send a prompt** (`UserPromptSubmit`, runs in the background): if
  coaching is on, a separate grader (Sonnet, via `claude -p`) scores the
  prompt with the rubric. It sees the prompt and my last 3 prompts, not
  Claude's answers.
- **While Claude's answer appears** (`MessageDisplay`): adds one line to the
  bottom of the answer on screen, such as
  `Prompt: 3.6/5 · Solid · weakest: Context`. The end of the answer can wait
  up to 30 seconds for the score. This only changes what I see: Claude never
  reads the score, so it doesn't affect Claude's answers.
- **When Claude finishes** (`Stop`): backup. If the score couldn't be shown in
  the answer, it shows as a Claude Code notice instead.

Scores and prompts are saved to a private learning log in Claude Code's plugin
data folder on my computer (`~/.claude/plugins/data/...`), never in this repo.
The script is `scripts/session_coach.py`.
