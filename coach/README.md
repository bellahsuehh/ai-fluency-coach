# AI Fluency Coach plugin

A Claude Code plugin that coaches me to work well with Claude. It scores my
prompts with a rubric based on Anthropic's AI Fluency lessons, points out the
weakest areas with a tip and a link to the lesson behind it, and suggests a
better version. It's a learning project: its instructions and records improve
over time; Claude itself doesn't change.

## What works now

- **`/ai-fluency-coach:coach [prompt]`**: scores a prompt before I send it,
  without running it. With no prompt, it scores my last message. Add `details`
  for all 7 scores. The grading happens in a separate helper
  (`agents/coach-grader.md`), so only the short result appears in my chat.

## Coming next

- **Coach output style**: turns coaching on for a whole session, with a small
  score next to each prompt and a private record of my progress.
- **Prompt-watcher hook** (`/coach-on`, `/coach-off`): scores each prompt
  automatically while coaching is on.
- **prompt-tester** helper: runs an original and a rewritten prompt side by side.
- **fact-checker** helper: checks Claude's answers for invented facts.

## Files

- `.claude-plugin/plugin.json`: the plugin's name and description
- `skills/coach/`: the `/coach` command, the rubric, and the source list
- `agents/`: helpers that work in their own separate session
- `hooks/`: automatic checks (coming soon)
