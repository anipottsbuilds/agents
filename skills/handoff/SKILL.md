---
name: handoff
description: Save a short brief so another agent or a fresh session can pick up this work, then give the user a ready to paste kickoff prompt. Use only when the user asks for a handoff.
disable-model-invocation: true
---

# handoff

A handoff is a brief, not a transfer. It carries context to the next session.
The current chat, its files and its permissions stay where they are. If the
runtime has a native way to move a chat and the user asked for that, use it
instead.

## write the brief

Save it as `YYYY-MM-DD-<subject>.md`, where the subject is 1 to 4 lowercase
hyphenated words. Use the handoff folder the user's agent instructions name;
otherwise use `~/handoffs/`. If the name exists, add the next free `-v2`,
`-v3` suffix. Never overwrite a brief or keep it in temporary storage.

If the user said what the next session is for, that is the brief's focus.
Include only what the receiver needs:

- the outcome wanted, what is done, and the concrete next step.
- where this came from: agent, session ID, host, working directory, and the
  exact transcript path when the runtime exposes one (see below). Report a
  missing path instead of guessing from the newest file.
- changed paths, relevant commits, checks that ran, and known limits.
- what the user already authorized, any review or approval gate they set, and
  anything the receiver must leave alone.

Point to existing files by absolute path and host instead of copying them. Keep
observations separate from advice. Leave out passwords, keys, tokens and
unrelated sensitive material.

| runtime | session transcripts live under |
| --- | --- |
| claude code | `~/.claude/projects/<project>/<session-id>.jsonl` |
| codex | `~/.codex/sessions/<yyyy>/<mm>/<dd>/` |
| other | wherever the runtime documents them, or say none is exposed |

If the receiver is on another machine, confirm the brief and the files it names
are reachable there. The same path on two machines is two different files.

## name the receiver

When the user names the receiving agent, end the brief with:

```
---
handoff to <agent> (peer, not a delegate)
- pick this up as a full engineer and take it end to end.
- read this brief and the files it names, then check live state before acting.
- the reasoning above is a peer's recommendation. weigh it and correct what's wrong.
---
```

## give the kickoff prompt

After saving, give one fenced prompt in the user's own tone with the real
mission, host and saved path, no placeholders. It tells the receiver to read
the brief, check live state, and continue within the authorization recorded
there. Keep any review or approval gate the brief records, and add no new
"wait for go" step. If you can message the other session directly, send it
yourself; otherwise the user pastes it.
