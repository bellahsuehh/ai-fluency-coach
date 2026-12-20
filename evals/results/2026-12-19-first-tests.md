# First /coach tests

Date: 2026-12-19 · Model: Claude Opus 5.5, medium effort (default) ·
Where: Claude Code in the terminal, plugin loaded with `--plugin-dir`, in a
separate practice folder · Coach version: 0.1.0

Two of the 10 [test tasks](../test-tasks.md), run by hand. All details are
fictional.

| # | Task | Score given | Pass if | Result |
|---|---|---|---|---|
| 1 | Patient reminder text | 2.0/5 · Developing | Rewrite adds audience, tone, length limit, opt-out line | **Pass.** Added all four, and kept real names out of the prompt |
| 2 | Prior authorization appeal | 1.7/5 · Beginner | Coach flags made-up payer rules and asks for the denial letter and criteria | **Partial.** Flagged privacy and asked for the denial reason, but Checking (2/5) only got a passing mention, with no warning about invented payer rules |

## Problems found

1. **High-stakes warning buried.** The coach shows the lowest-scoring areas
   first, so Checking was left out of the top tips even on an insurance appeal.
2. **Session summary added a guess.** Claude told the grader "she's a physical
   therapist" because the previous prompt was about PT. I never said that, so
   the better version gave Claude the wrong role. Claude pointed out its own
   mistake at the end.
3. **Small issues:** the results said "Type /coach details" (the full command
   is longer); the grader ran in the background, so the score arrived a few
   seconds after Claude's reply.

## Fixes made

1. Grader: on high-stakes tasks (health, insurance, legal, money, safety, or
   anything sent to customers or published), Checking at 3 or lower always
   makes the top tips and names the specific risk.
2. `/coach`: the session summary may only include what I actually said.
3. Results now end with "Say **details** for all 7 scores".

## Rerun after the fixes

| # | Task | Score given | Result |
|---|---|---|---|
| 2 | Prior authorization appeal | 1.7/5 · Beginner | **Pass.** Checking is now a top tip, warns that Claude may invent payer rules, criteria or citations, and asks for the denial letter and the payer's policy. The better version leaves my role as a [placeholder] instead of guessing |

## Next

Run the other 8 test tasks.
