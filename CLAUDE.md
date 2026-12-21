# AI Fluency Coach

A Claude Code plugin that coaches people to use Claude well: better prompts,
awareness of AI's limitations, verification, efficient usage, and picking the
right tool. General-purpose, with healthcare as the showcase domain.
This is a public portfolio project by a non-engineer, so clarity matters more
than cleverness.

## Folders
- coach/            the plugin: /prompt-review skill,
                    /coach-on and /coach-off, prompt-watcher hook,
                    /coach-progress, coach-grader subagent
- coach/skills/coach/principles/   coaching knowledge: links to Anthropic lessons
- examples/         before-and-after prompts with explanations
- coach/skills/coach/rubric.md   the scoring rubric
- evals/            test tasks, results
- .claude/skills/coach-update/   /coach-update: checks Anthropic's sources
                    for changes and proposes coach edits for Bella to
                    approve (works only in this folder, not in the plugin)

## Hard rules
- No real patient data. Every healthcare example is made up, uses obviously
  fake names, and is labeled "Fictional example."
- No secrets: no API keys, tokens, emails, or personal info in any file.
- Never copy Claude Academy course text. Coach principles come only from
  Anthropic's official lessons, docs, blog and news posts, always credited
  and linked.
- Never commit HANDOFF.md, notes/, or the learning log.
- Don't overclaim. Describe what the coach does, including its limits.

## How to work
- Before ANY change or commit: show a plain-language plan, ask 3 clarifying
  questions, and wait. For minor fixes (one file, no change in meaning or
  behavior, e.g. typos, formatting, broken links), ask up to 3.
  If unsure whether it's minor, treat it as not minor.
  This applies to building this project, not to the coach's own responses.
- Keep each change small and say what it does and why.
- Always ask before committing or pushing.
- Test the coach in a separate practice folder, not in this repo, so these
  build rules don't mix with the coach's behavior.

## Experiments and evals
- Every eval run records the date, the Claude model,
  and where it was run (Claude Code or the Claude app).
- Record results as they happened, including surprises and failures.