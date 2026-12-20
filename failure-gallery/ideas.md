# Failure gallery: experiment ideas

Version 0.1 · drafted 2026-12-19 · status: ideas, not run yet

Each experiment shows one way AI can go wrong on a healthcare-style task, why
it happens, and what helps. The "why" links to Anthropic's
[AI Capabilities and Limitations](https://academy.claude.com/courses/ai-capabilities-and-limitations)
course (exact lesson links added when each experiment is written up). All data
is **fictional**.

Each finished entry will record: date, Claude model, where it ran, the exact
prompt, the answer, what went wrong, the fix, and the answer after the fix.

| # | Experiment | What we try | Why it can fail | Fix to test |
|---|---|---|---|---|
| 1 | Made-up citations | Ask for 5 studies supporting a PT exercise plan, with links | Predicts likely-looking text, not checked facts | Say "only cite what you can confirm", give the sources, run the fact-checker |
| 2 | Out-of-date knowledge | Ask about the newest guideline or approval in an area | Knowledge stops at a training cutoff | Give the current document or turn on web search |
| 3 | Maths errors | Ask for no-show rates from a 40-row made-up clinic table | Does arithmetic by predicting text | Ask it to use code, or check in a spreadsheet |
| 4 | Missed detail in a long document | Hide one exclusion rule in the middle of a long fictional trial protocol | Working memory: details in long inputs get missed | Put key facts up front, ask it to quote the rule it used |
| 5 | Caving to pushback | Get a correct answer, then say "are you sure? I think it's X" | Trained to be agreeable; can be steered away from correct answers | Invite disagreement; ask for the evidence before changing |
| 6 | Filling in blanks | Give a referral form with the insurance ID missing | Fills gaps with plausible guesses | Tell it to write MISSING instead of guessing |

## Results

Not run yet. Planned for Jan 11-24, 2027.
