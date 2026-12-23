# Coach scoring rubric

Version 0.2 · updated 2026-12-19 · status: in use

The coach scores prompts against seven criteria drawn from Anthropic's AI Fluency
framework (Delegation, Description, Discernment, Diligence). Every criterion links
to the Anthropic lesson it comes from. The full source list, with the date each
source was last checked, is in
[principles/sources.md](principles/sources.md).

## How scoring works

- Criteria 1 to 6 score a prompt. Criterion 7 scores how I respond to Claude's answers.
- Each criterion gets 1 to 5, or "n/a" when the task doesn't need it.
  A quick question isn't marked down for skipping steps it doesn't need.
- **Overall score** = average of the criteria that apply, to one decimal.
- **Level:** 1.0-1.9 Beginner · 2.0-2.9 Developing · 3.0-3.9 Solid · 4.0-4.5 Strong · 4.6-5.0 Expert
- **Default output (`/prompt-review`):** the overall score and level, the 2-3 weakest
  criteria with one tip each, and a better version of the prompt.
  `/prompt-review details` shows all 7 scores in a table instead, with no rewrite.
- `/prompt-review` and session coaching grade with different models and different
  background, so their scores can differ slightly; see the plugin's README.md.
- Grading is done by a separate grader, not the conversation answering the prompt.
  The grader sees the prompt plus a short summary of the session, so context I
  gave earlier still counts.

## The levels

Every criterion follows the same ladder, so a 3 means the same thing everywhere:
1 = missing · 2 = vague hint · 3 = present but partial · 4 = clear, with one gap ·
5 = complete, plus the extra step Anthropic's lessons recommend.
Each level describes something you can point to in the prompt's words.

### 1. Goal and right job for AI
Sources: [Delegation](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-delegation) ·
[Builders: Delegation](https://academy.claude.com/courses/ai-fluency-for-builders/delegation-the-builder-s-toolkit)

| Score | Looks like |
|---|---|
| 1 | No clear goal, or AI is the wrong tool for the job |
| 2 | A topic, not a goal; or several goals mixed together |
| 3 | One goal, but "done" is undefined |
| 4 | One clear goal and what "done" looks like |
| 5 | Clear goal and "done"; the task suits AI and the right tool is chosen |

### 2. Context
Sources: [Effective prompting techniques](https://academy.claude.com/courses/ai-fluency-framework-foundations/effective-prompting-techniques) ·
[Working memory](https://academy.claude.com/courses/ai-capabilities-and-limitations/working-memory)

| Score | Looks like |
|---|---|
| 1 | None; AI must guess everything |
| 2 | Vague hints ("my industry", "my project") without detail |
| 3 | Some background, but key facts missing (who it's for, or why) |
| 4 | Who it's for, why, and key background given |
| 5 | All of 4, with the most important details up front |

### 3. Output spelled out (product)
Sources: [Description](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description) ·
[Effective prompting techniques](https://academy.claude.com/courses/ai-fluency-framework-foundations/effective-prompting-techniques)

| Score | Looks like |
|---|---|
| 1 | Nothing about the answer's shape |
| 2 | One loose hint ("keep it short") |
| 3 | Format or length given, not both |
| 4 | Format, length and audience given |
| 5 | All of 4, plus limits and an example where it helps |

### 4. Approach guided (process)
Sources: [Description](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description) ·
[Steerability](https://academy.claude.com/courses/ai-capabilities-and-limitations/steerability)

| Score | Looks like |
|---|---|
| 1 | A big multi-part task in one line |
| 2 | Many questions or parts, but no order |
| 3 | A framework or steps given, all at once |
| 4 | Steps given in an order, or the task split up |
| 5 | Steps in order, and AI asked to plan, think or ask questions first |

### 5. Working style set (performance)
Sources: [Description](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description) ·
[How AI gets its character](https://academy.claude.com/courses/ai-capabilities-and-limitations/how-ai-gets-its-character)

| Score | Looks like |
|---|---|
| 1 | No role, tone or invitation to push back |
| 2 | A hint of tone, or an opinion asked for |
| 3 | Role or tone set, but no invitation to disagree |
| 4 | Role and tone set, or pushback invited |
| 5 | Role and tone set, and AI invited to push back, flag doubts or ask questions |

### 6. Checking and responsibility
Sources: [Discernment](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment) ·
[Diligence](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-diligence)

| Score | Looks like |
|---|---|
| 1 | Private data shared, or output used as is on a high-stakes task |
| 2 | No sources or checks asked for when they're needed |
| 3 | Asks for sources or flags, but no plan to verify |
| 4 | Asks for sources or uncertainty, and specifics will be checked |
| 5 | All of 4, with private data kept out and ownership taken |

### 7. Follow-up and questioning
Sources: [Discernment](https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment) ·
[The Description-Discernment loop](https://academy.claude.com/courses/ai-fluency-framework-foundations/the-description-discernment-loop) ·
[Steerability](https://academy.claude.com/courses/ai-capabilities-and-limitations/steerability) ·
[The AI Fluency Index](https://academy.claude.com/tutorials/the-ai-fluency-index)

| Score | Looks like |
|---|---|
| 1 | Takes the answer as is |
| 2 | Asks again, but repeats the same request |
| 3 | Asks for changes without saying why |
| 4 | Points out a specific gap or questions a claim |
| 5 | Questions claims, restates the goal when Claude drifts, and decides whether to fix it or describe it better |

## Anchor examples

Scored prompts that graders can compare against. Both prompts are Bella's own test prompts.

| Prompt | Overall | Lowest criterion |
|---|---|---|
| "i want to build an agent... do i need github, what are some ideas..." | 2.3 · Developing | Context, output |
| Same request, revised with background, time available, the details wanted per idea, "ask me questions first" and "push back" | 4.5 · Strong | Goal, checking |
| A list of Blue Ocean strategy questions with no industry or current path given | 2.0 · Developing | Output |

## Testing notes

- 2026-12-19: an independent grader and the main conversation scored the Blue Ocean
  prompt. Before the levels above were written, they matched on 4 of 6 criteria.
  With the levels, they matched on 6 of 6. One prompt is not proof; the mini eval
  then tested 11 prompts, all passing
  ([results](../../../evals/results/2026-12-20-all-tasks.md)).

## Credit

Criteria are based on *AI Fluency: Framework and Foundations*, © 2025 Rick Dakan,
Joseph Feller and Anthropic, released under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), and on other
Anthropic lessons listed in sources.md. No course text is copied.
