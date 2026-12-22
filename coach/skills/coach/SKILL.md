---
name: prompt-review
description: Score one of my prompts with the coaching rubric, show the weakest areas, and suggest a better version. Only runs when I type /prompt-review.
disable-model-invocation: true
argument-hint: "[details] [prompt text, or leave empty for my last prompt]"
---

# /prompt-review

Bella wants feedback on one prompt. The grading happens in a separate helper
(the `coach-grader` subagent), so the long rubric stays out of this chat and
the score isn't swayed by the conversation.

What Bella typed after /prompt-review: $ARGUMENTS

## Steps

1. **Pick the prompt.**
   - If the text after /prompt-review only points to an earlier message
     (for example "the one before" or "my grocery prompt"), use that message.
   - Otherwise, if she typed text after /prompt-review, that text is the prompt.
   - If she typed nothing (or only "details"), use her last message before /prompt-review.
   - If the first word is "details", she wants the full breakdown (see step 3).
2. **Write a short session summary** of 2-3 sentences: what she's working on and
   any context she gave earlier that the prompt relies on. If she has replied
   to one of your answers in this chat, add one sentence on how she responded.
   Only include what she actually said. Don't guess her job, role or goals
   from earlier topics. Don't judge the prompt yourself.
3. **Call the `coach-grader` subagent** and wait for its result. Send it:
   - the prompt, word for word, between `<prompt_to_grade>` and
     `</prompt_to_grade>` tags
   - the session summary
   - the mode: `details` if she asked for details, otherwise `standard`
   - the rubric's location: `${CLAUDE_SKILL_DIR}/rubric.md`
4. **Show the grader's result exactly as it came back.** Don't add your own tips.
5. **Stop.** Don't carry out the prompt or the better version unless she asks.

If she replies "details" after a result, call the grader again with the same
prompt and summary in `details` mode, and show that result.
