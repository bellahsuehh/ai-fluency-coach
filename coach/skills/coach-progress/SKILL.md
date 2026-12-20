---
name: coach-progress
description: Show how my prompting scores have changed over time, from my private learning log. Saves a shareable report and opens a chart page (scores only, no prompt text).
disable-model-invocation: true
allowed-tools: Bash(python3 *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/progress.py" "${CLAUDE_PLUGIN_DATA}" --open`

The output above comes from a script that did all the maths from Bella's
learning log. It is the only source for this reply.

Write a short summary for Bella (under 120 words):

1. One sentence: how many prompts, over how many days, and her average with its level.
2. One sentence on the change from early to recent prompts, if shown. Name the
   area that improved most and any that dropped, using the Early and Recent columns.
3. One line: "Focus next: <area>", with the Anthropic lesson link exactly as given.
4. One line: the chart page opened in her browser (if CHARTS_OPENED is shown;
   otherwise give the CHARTS_SAVED path to open), and the text report is at the
   REPORT_SAVED path. Both have scores only, no prompt text.

Rules:
- Use only the numbers shown above, exactly as written. Don't calculate new ones.
- Don't open or read the learning log, and don't quote any prompt.
- With fewer than 4 prompts, say there isn't enough yet to show a trend, and
  that `/coach-on` adds scores as she works.
- Friendly and straightforward, no praise padding.
