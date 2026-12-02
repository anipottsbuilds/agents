---
title: archived claude code tools
description: historical plugins and hooks preserved after their compatibility window ended.
products: [cc, lore, time]
updatedAt: "2026-12-02T16:00:00-05:00"
status: archive
evidence: [official-source, open-question]
sources: [anthropic-features-overview]
redirects: [/archive/, /legacy/]
voice: frozen
navigation:
  scope: claude-code
  order: 90
---

these tools predate the current handbook. their promised compatibility
window ended on november 5, 2026. historical source and installation references
remain available; ongoing compatibility with new runtime releases is not promised.

## historical installation paths

```text
/plugin marketplace add anipotts/claude-code-tips
/plugin install cc@anipotts
/plugin install lore@anipotts
/plugin install time@anipotts
```

the standalone hooks under `hooks/` are also preserved as historical source.

## what happens next

the compatibility commitment has ended. the default branch retains the source
and the `legacy-tools-final-2026-11-05` tag name remains a historical reference.
archived plugins have no recurring test schedule. relevant source changes and
manual workflow dispatches can still run their checks.

the current replacements are native agent instructions, skills, hooks, git
history, and the guides on this site.
