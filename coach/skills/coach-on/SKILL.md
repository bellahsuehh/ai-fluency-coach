---
name: coach-on
description: Turn on session coaching. Each prompt I send gets a one-line score under Claude's answer, and the score is saved to my private learning log. Text typed after the command is answered as a normal request.
disable-model-invocation: true
allowed-tools: Bash(python3 *)
argument-hint: "[optional: your first prompt]"
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/session_coach.py" on "${CLAUDE_SESSION_ID}" "${CLAUDE_PLUGIN_DATA}"`

Bella's request (she typed it after the command):

<request>
$ARGUMENTS
</request>

The command output above only switched coaching on in the background. It is
not her message and needs no reply.

- If the request above has text, it is Bella's real message. Do it now,
  fully, exactly as if she had sent it on its own. Don't mention coaching
  and don't ask her to send it again. The score line appears by itself.
- If the request is empty, reply with one short sentence: session coaching
  is on, each prompt gets a score line under the answer, and `/coach-off`
  turns it off.
