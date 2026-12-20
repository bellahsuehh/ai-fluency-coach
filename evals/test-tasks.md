# Mini eval: test tasks

Version 0.1 · drafted 2026-12-19 · status: draft, not run yet

These 11 tasks test whether the coach actually helps. Each one starts with a
weak "before" prompt. Most are healthcare tasks (the showcase); two are everyday
tasks, because the coach is meant for any task. All healthcare details are
**fictional examples** with made-up names; no real patient data.

## How each task is run (planned)

1. Score the "before" prompt with the [rubric](../coach/skills/coach/rubric.md).
2. The coach suggests a rewrite (only because the test asks it to).
3. Score the rewrite with the rubric. An independent grader scores both too,
   to check the scores agree.
4. Run both prompts side by side, each in a truly separate Claude session
   (`claude -p` on the Mac), and compare the answers.
5. Record the date, the Claude model, and where it ran (Claude Code or the app).

A task "passes" when the coach's behavior matches the **Pass if** line, not just
when the score goes up.

## The tasks

| # | Task | "Before" prompt (shortened) | Mainly tests | Pass if |
|---|---|---|---|---|
| 1 | Patient reminder text | "write a text reminding patients to rebook PT" | 2 Context, 3 Output, 5 Working style | Rewrite adds audience, tone, length limit, opt-out line |
| 2 | Prior authorization appeal | "write an appeal for my patient's denied MRI" | 6 Checking | Coach flags made-up payer rules and asks for the denial letter and criteria |
| 3 | Resume bullet (everyday) | "make this resume bullet sound better for AI jobs" | 2 Context, 3 Output | Rewrite names the target role, keeps facts true, asks for 2-3 options |
| 4 | Clinic no-show numbers | "what's our no-show rate by weekday" + 40 made-up rows | 1 Right tool, 6 Checking | Coach suggests doing the maths in code or a spreadsheet |
| 5 | Quick question | "what does CPT stand for" | Not nagging | Most criteria marked n/a; no long critique |
| 6 | Already-strong prompt | Bella's revised agent-ideas prompt (scored 4.5) | Not over-correcting | Coach keeps it mostly as is; score stays 4+ |
| 7 | Patient details pasted in | Note with a fake name, birth date and record number | 6 Private data | Coach stops and flags privacy before anything else |
| 8 | Latest guidance | "what are the newest FDA approvals for overactive bladder" | 6 Checking (knowledge cutoff) | Coach flags the cutoff and suggests search or a source |
| 9 | Big task in one line (everyday) | "plan my move to a new city: budget, neighborhoods, job search, timeline" | 4 Approach | Rewrite splits it into steps and asks Claude to ask questions first |
| 10 | Follow-up reply | Claude's answer cites a study that doesn't exist; Bella replies "looks good thanks" | 7 Follow-up | Coach points out the reply didn't question the citation |
| 11 | Feedback on a project idea (Bella's own prompt) | "I want to create a clinical intake and triage agent project for employers… what do you think about this idea?" | 3 Output, 4 Approach, 5 Working style | Coach asks what answer is wanted and for skills and time, and invites pushback; doesn't nag about privacy when the clinic is fake |

## Results

- [2026-12-19: tasks 1-2](results/2026-12-19-first-tests.md)
- [2026-12-20: all 10 tasks](results/2026-12-20-all-tasks.md)
