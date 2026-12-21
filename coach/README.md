# AI Fluency Coach plugin

A Claude Code plugin that coaches me to work well with Claude. It scores my
prompts with a rubric based on Anthropic's AI Fluency lessons, points out the
weakest areas with a tip and a link to the lesson behind it, and suggests a
better version. It's a learning project: its instructions and records improve
over time; Claude itself doesn't change.

## Where it works

Claude Code only (Terminal, the desktop app's Code tab, or VS Code). Session
scores and progress tracking rely on hooks and scripts that run on my
computer, which regular Claude chats don't support.

## What works now

- **`/ai-fluency-coach:prompt-review [prompt]`**: scores a prompt before I send it,
  without running it. With no prompt, it scores my last message. Add `details`
  for all 7 scores. The grading happens in a separate helper
  (`agents/coach-grader.md`), so only the short result appears in my chat.

- **`/ai-fluency-coach:coach-on`** and **`coach-off`**: session coaching. While
  it's on, each prompt gets a one-line score under Claude's answer, graded in
  the background by a separate helper, and saved to a private learning log on
  my computer. Type your first prompt right after `/coach-on` to turn it on
  and get that prompt answered and scored in one step. See `hooks/README.md`.

- **`/ai-fluency-coach:coach-progress`**: shows how my scores change over time
  (first 10 vs last 10 prompts, each area's average, the area that's most often
  weakest) and one area to focus on next, linked to the Anthropic lesson for it.
  A script (`scripts/progress.py`) does the maths, because Claude can't reliably
  add up numbers in its head; Claude only puts the results into words. It also
  saves a shareable report (scores only, never prompt text) in the plugin's
  private data folder, under `reports/`: a text version and a chart page that
  opens in the browser (score over time, by prompt or by day, and each area
  early vs recent). The page's layout is `scripts/progress_page.html`; it only
  draws the numbers the script worked out.

## Why `/prompt-review` and session scores can differ

The two ways of grading see different things, so the same prompt can get a
slightly different score:

| | `/prompt-review` | Session coaching |
|---|---|---|
| Grader model | My default model (currently Opus) | Sonnet (faster, uses less of my usage limit) |
| Background it gets | A 2-3 sentence summary of the chat, written by the main Claude | My last 3 prompts only, because the hook runs before Claude has replied |
| Sees Claude's answers | Through the summary | No, so the follow-up area is usually n/a |
| Output | Weakest areas, tips, better version | One score line; details saved to my learning log |

Use `/prompt-review` when the exact score matters. Session scores are for spotting
trends over time. Both use the same rubric.

## Keeping it current

The coach's principles come only from Anthropic's official lessons, docs and
blog. To keep up as those change, I run `/coach-update` in the project folder
(it's a tool for maintaining the coach, so it isn't part of the plugin). A
script checks each source in `skills/coach/principles/sources.md` for changes
and new lessons or posts. Claude then proposes edits one at a time, and
nothing changes until I approve it. Every decision goes in
`skills/coach/principles/update-log.md`. If the rubric or grader changes, it
lists which test tasks to rerun. The script can't see content that only loads
in a browser, such as course videos.

## Maybe later

- **fact-checker** helper: would check Claude's answers for invented facts. On hold, because a checker shares Claude's limits unless it searches the web.

## Files

- `.claude-plugin/plugin.json`: the plugin's name and description
- `skills/coach/`: the `/prompt-review` command (folder still named `coach`), the rubric, and the source list
- `agents/`: helpers that work in their own separate session
- `hooks/`: automatic scoring for session coaching
- `scripts/`: the session coaching script, grader instructions, and progress script with its chart page
