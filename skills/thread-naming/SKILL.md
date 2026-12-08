---
name: thread-naming
description: Rename agent chats and sessions by the work they deliver, in Codex, Claude Code and other agents. Use when the user asks to rename a chat, clean up chat titles, or sweep a project's titles. File, code symbol and product naming are separate work.
---

# thread naming

If the user's instructions name a naming policy, read it first; it wins
over the defaults below.

## choose the scope

Rename only what the user asked for: this chat, one project's chats, or a
global sweep when they say so. General cleanup of code or files does not
include renaming chats.

## choose the title

Read enough of each chat's actual conversation to name what it delivers. A
generated title or summary alone is not enough.

- prefer one lowercase word for the subject. use a hyphen or a meaningful dot
  only when one word would lose it.
- no slashes, spaces, dates, status, machine, model or role prefixes, numeric
  suffixes, middle dots, bullets, emoji or invented labels.
- the project already gives context, so leave its name out. two projects may
  each have a `design` chat.
- a title the user asks for wins over these defaults.

Examples: a chat shipping a release is `release`, a chat confined to one
integration is `meta`, a chat fixing how agents pick titles is
`thread-naming`.

Check the other titles in the same project first. Two chats with the same title
mean their lineage needs sorting out; never add a number to hide it. Leave an
ambiguous chat unchanged and report it.

## rename and read back

| runtime | how to rename |
| --- | --- |
| codex app | `set_thread_title` with the exact thread ID, then read it back with `read_thread` |
| codex cli | `python3 <this skill's folder>/scripts/rename.py <thread-id> <title>`, which checks for a same-project collision, renames through Codex's native API and reads the name back |
| claude code desktop app | the app's session title tool for this session |
| claude code terminal | give the user `/rename <title>` to type; a new session can start named with `claude -n <title>` |
| other | propose the title and say it was not applied |

Omit the ID only when renaming the chat you are in. In Codex, your own thread ID
is `$CODEX_THREAD_ID`. Never resume, fork or
message a running session just to rename it, and never edit transcript files or
session indexes. If a runtime cannot rename safely, report the target as
pending with the exact proposed title.

For a sweep, keep an old title, new title list keyed by native ID so every
change can be reversed. Report the changes and any hosts or sessions you could
not reach; call a sweep global only if it covered everything. A rename is
metadata only; it says nothing about whether the work is done.
