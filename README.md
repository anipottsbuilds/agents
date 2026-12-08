# agents

a casual guide to working with agents.

sharp tools for keeping track of lots of agent sessions at once, and a few
principles for staying sane while you do it.

## principles

- know what done looks like before you start.
- build it so it's minimally maintainable once it's live. once it's in
  production, you don't need to worry about it so much.
- the point is to get your life back, so you can spend more time doing what you
  want to do.

## tools

tools land here once they've proven themselves in my own projects.

- [handoff](skills/handoff/SKILL.md): save a short brief so another agent or a
  fresh session can pick up your work, plus a ready to paste kickoff prompt.
  works in claude code, codex and other agents.
- [thread-naming](skills/thread-naming/SKILL.md): rename agent chats by the work
  they deliver, so you can find them again. renames natively in codex and claude
  code, and proposes a title anywhere else.
- [smart-plugs](skills/smart-plugs/SKILL.md): let an agent switch anything that
  plugs into an outlet, like a lamp or a fan, through a local wemo plug. no
  cloud account, and it checks the plug's identity before every switch.
- [watch-game](skills/watch-game/SKILL.md): ask for a game and the agent finds
  where it's officially on, checks blackouts, and opens it on a service you
  already have.

each tool is one folder with a `SKILL.md`. copy them into your agent's skills
folder:

```bash
git clone https://github.com/anipottsbuilds/agents
cp -R agents/skills/* ~/.claude/skills/   # claude code
cp -R agents/skills/* ~/.agents/skills/   # codex
```

built by [ani potts](https://anipotts.com). MIT license.
