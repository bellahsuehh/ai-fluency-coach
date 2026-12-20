---
name: coach-off
description: Turn off session coaching for this session.
disable-model-invocation: true
allowed-tools: Bash(python3 *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/session_coach.py" off "${CLAUDE_SESSION_ID}" "${CLAUDE_PLUGIN_DATA}"`

Tell Bella in one short sentence that session coaching is off. Nothing else.
