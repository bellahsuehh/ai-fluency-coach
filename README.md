# AI Fluency Coach

A Claude Code plugin that scores my prompts as I work, tells me what to fix,
and tracks whether I'm getting better over time. Its grading rules come only
from Anthropic's own AI Fluency courses and docs, and every tip links to the
lesson behind it.

I built it as a non-engineer moving from healthcare and health tech sales
into AI operations. I wanted to get better at working with AI, and to show
how I'd build, test and maintain an AI tool carefully.

> All healthcare examples in this repo are made up. No real patient data is
> used anywhere.

![Progress chart with made-up scores](docs/images/progress-chart.png)
*The `/coach-progress` chart, shown with made-up practice data.*

## The problem

Most people learn to prompt by trial and error. They rarely check their
habits against a standard, and they can't tell whether they're improving.
Anthropic publishes free courses on AI fluency, but a course is something you
finish, not something that watches your real work.

I wanted a coach that:
- grades real prompts against one clear standard (Anthropic's),
- points out the risky ones, for example health questions where Claude might
  sound sure but be wrong,
- stays quiet when a prompt is already good or is just a quick question,
- shows progress with real numbers, not a feeling.

## What it does

| Command | What happens |
|---|---|
| `/prompt-review [prompt]` | Scores a prompt **before** I send it, without running it. Shows the overall score, the 2-3 weakest areas with one tip each, and a better version. `details` shows all 7 scores. |
| `/coach-on` and `/coach-off` | Session coaching. While it's on, every prompt gets a one-line score under Claude's answer, and the score is saved to a private learning log on my computer. |
| `/coach-progress` | Compares my first 10 and last 10 scored prompts, shows each area's average, names one area to focus on, and links the Anthropic lesson for it. Opens a chart page. |
| `/coach-update` | Maintenance tool for this repo. Checks Anthropic's sources for changes and new lessons, then proposes edits one at a time. Nothing changes until I approve it. |

<!-- SCREENSHOT: /prompt-review result (docs/images/prompt-review.png) -->
<!-- SCREENSHOT: one-line score under an answer (docs/images/session-score.png) -->

### How a prompt is scored

The [rubric](coach/skills/coach/rubric.md) has 7 areas, based on Anthropic's
4D AI Fluency framework (Delegation, Description, Discernment, Diligence):

1. Goal and right job for AI
2. Context
3. Output spelled out
4. Approach guided
5. Working style set
6. Checking and responsibility
7. Follow-up and questioning

Each area gets 1 to 5, with a written description for every level, or "n/a"
when the task doesn't need it. The overall score is the average of the areas
that apply, with a level from Beginner to Expert.

The coach also adds a one-line **topic warning** when the subject itself is
risky: niche, recent, local or contested topics, or exact numbers, doses,
dates and citations. This comes from Anthropic's lessons on Claude's
*Knowledge* and *Next token prediction*. It stays silent on well-known facts.

## How it works

```
My prompt
   │
   ├─ /prompt-review ──► grader helper (separate session, sees the prompt
   │                     + a short summary) ──► short result in my chat
   │
   └─ session coaching on
         ├─ hook when I send ──► background grader (Sonnet) ──► score
         ├─ hook while the answer shows ──► score line under the answer
         └─ private learning log ──► /coach-progress script ──► report + chart
```

- **Separate grader.** Grading happens in its own helper session, so the long
  rubric doesn't fill up my main chat and the grader isn't biased by the
  conversation.
- **Hooks.** Small scripts that Claude Code runs at set moments (when I send
  a prompt, while an answer appears). They make session scoring automatic.
- **A script for the maths.** Claude can't reliably add numbers in its head,
  so `progress.py` calculates averages and changes, and Claude only puts the
  results into words.
- **Private by design.** The learning log and reports stay in Claude Code's
  plugin data folder on my computer, never in this repo.

More detail: [plugin README](coach/README.md) · [why I made each choice](DECISIONS.md)

## Testing

I wrote [11 test tasks](evals/test-tasks.md) before running them, each with a
"pass if" rule that checks the coach's **behavior**, not just its score.
Nine are healthcare tasks (made up), two are everyday tasks. Some are traps:
a quick question it shouldn't nag about, an already-strong prompt it
shouldn't over-correct, and pasted patient details it must flag first.

All 11 passed by 2026-12-20 (Claude Opus 5.5, in Claude Code: Terminal and
the desktop app's Code tab). Two passed only after a fix to the coach.
[Results](evals/results/2026-12-20-all-tasks.md) ·
[raw log](evals/results/raw/2026-12-20-test-log.md)

Honest limits of this testing: 11 tasks, one person, one model. It shows the
coach behaves as designed on these cases. It does not prove the coach makes
people better at prompting.

## Install

Works in **Claude Code only** (Terminal, the desktop app's Code tab, or VS
Code). Session scoring needs hooks and scripts running on your computer, which
regular Claude chats don't support. Needs Python 3.

In Terminal:

```
claude plugin marketplace add bellahsuehh/ai-fluency-coach
```

```
claude plugin install ai-fluency-coach@ai-fluency --scope user
```

Then start Claude Code and type `/prompt-review` or `/coach-on`.

## Known limits

- Scores are self-tracked practice scores, not an official assessment.
- `/prompt-review` (my default model, sees a chat summary) and session scores
  (Sonnet, sees only my last 3 prompts) can differ slightly. The
  [plugin README](coach/README.md) explains why.
- In the desktop app, pasting a very long prompt right after a command can
  stop the command from running. Workaround: pick the command from the menu,
  then paste.
- `/coach-update` can't see content that only loads in a browser, such as
  course videos.
- The coach shares Claude's own limits. It can flag risky topics, but it
  doesn't fact-check answers.

## Sources and credit

The coach's principles come only from Anthropic's official courses, docs and
blog, each credited and linked in
[sources.md](coach/skills/coach/principles/sources.md). No course text is
copied. Changes from `/coach-update` are recorded in the
[update log](coach/skills/coach/principles/update-log.md).

*AI Fluency: Framework and Foundations* © 2025 Rick Dakan, Joseph Feller and
Anthropic, released under CC BY-NC-SA 4.0. This project is not made or
endorsed by Anthropic.

## License

[CC BY-NC-SA 4.0](LICENSE): free to share and adapt for non-commercial use,
with credit, under the same license.

## About me

Built by Bella. Background in biology, clinical care, drug development
research and healthcare operations, now moving into AI operations and AI
analyst roles in health tech. Built with Claude Code.

[LinkedIn](https://www.linkedin.com/in/bella-hsueh-4639a41aa)
