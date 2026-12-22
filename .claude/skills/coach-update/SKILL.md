---
name: coach-update
description: Check Anthropic's lessons, docs and blog for changes and propose edits to the coach, one at a time, for Bella to approve. Only runs when Bella types /coach-update in this project folder.
disable-model-invocation: true
allowed-tools: Bash(python3 .claude/skills/coach-update/check_sources.py*)
---

# /coach-update

Keeps the coach current with Anthropic's official lessons. You propose; Bella
decides. **Never edit a coach file before Bella says yes to that change.**

## Step 1: what changed

!`python3 .claude/skills/coach-update/check_sources.py`

The script above checked every link in `coach/skills/coach/principles/sources.md`
and the Claude blog feed. Use its result as the only record of what changed.

- **FIRST_RUN: yes** means there's nothing to compare yet. Tell Bella, ask if
  you should save the starting fingerprints (Step 5), and stop there.
- **FAILED** pages couldn't be read. List them in one line each, tell Bella
  their last saved version was kept, and suggest running `/coach-update` again later.
- Some Academy content (videos, transcripts, the behavior list in the
  "Behavioral Indicators" tutorial) only loads in a browser, so the script
  can't see changes there. Mention this once in the summary; don't guess.

## Step 2: read only what matters

- **CHANGED**: read the changed lines shown. Open the page (WebFetch) only if
  the lines aren't enough to tell what the change means.
- **NEW_LINKS**: judge each by its title. Keep only items about prompting,
  Claude's limitations, checking answers, choosing the right tool, or working
  with Claude day to day (the rubric's areas C1-C7 and the answer checks).
  Skip product launches, customer stories, security and enterprise news.
  Read the kept ones (WebFetch).
- Only use Anthropic's official sites: academy.claude.com, anthropic.com,
  claude.com, claude.dev, platform.claude.com, code.claude.com, docs.claude.com,
  support.claude.com.

## Step 3: short summary for Bella

Under 120 words: how many sources checked, how many changed, how many new
items worth a look, how many failed. Then list the changes you'll propose,
one line each. If nothing affects the coach, say so and go to Step 5.

## Step 4: propose changes, one at a time

For each proposed change, show:

**Change [n] of [total]: [short title]**
- **Source:** [page name](link), and its date if shown
- **What it says now:** one or two sentences in your own words. Never copy
  course text.
- **File:** which coach file changes (`rubric.md`, `principles/sources.md`,
  `agents/coach-grader.md`, or `scripts/session_grader_instructions.md`)
- **Before / after:** the exact lines, in code blocks
- **Why:** one sentence on how this keeps the coach in line with the source

Ask: **Yes, no, or edit?** Wait for her answer before the next change.

- **Yes:** make exactly that edit, nothing else.
- **Edit:** use her wording, show it once more, and apply it after she agrees.
- **No:** don't change anything.

A new source that's worth keeping becomes its own change: a new row in
`sources.md` with what it's used for and today's date.

Rules:
- Principles come only from Anthropic's official materials, credited and linked.
- When two Anthropic sources disagree, the newer one wins; say which is newer.
- Small edits. Don't reword parts of the rubric the source doesn't touch.
- Don't overclaim: the coach's instructions improve, Claude itself doesn't.

## Step 5: wrap up

1. Ask once: **"Update the 'Last checked' date in sources.md to today for the
   [N] sources that were read?"** Apply only if she says yes.
2. Ask: **"Save today's fingerprints as the new starting point?"** If yes, run
   `python3 .claude/skills/coach-update/check_sources.py --save`.
3. If any approved change touched the rubric or the grader instructions,
   look at the "Mainly tests" column in `evals/test-tasks.md` and list which
   test tasks to rerun, by number, with one line on why.
4. Add one entry to `coach/skills/coach/principles/update-log.md` (newest at
   the top) and show it to her first:
   ```
   ## [date]
   - Checked [N] sources; [N] changed; [N] new items reviewed.
   - [Change title]: [file]. Source: [page name](link). Approved by Bella.
   - Declined: [change title] (one line, if any)
   - Test tasks to rerun: [numbers], or "none"
   ```
5. Don't commit. Ask Bella if she wants to commit, as the project's
   CLAUDE.md says.
