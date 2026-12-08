---
name: watch-game
description: Find where a live or upcoming sports game is officially broadcast and open it on a service the user already has. Use when the user asks to watch, find or put on a game. Buying subscriptions and unlicensed streams are out of scope.
---

# watch a game

Ask for a game the way you'd ask a friend, and the agent works out where it's
on tonight and puts it on, using only services you already have.

## prerequisites

| needs | check | policy | if unavailable |
| --- | --- | --- | --- |
| a browser the agent can drive | `open` a page with the runtime's browser tool | the runtime's own approval | give the user the broadcaster and a direct link instead of opening it |
| the user's services | `test -f services.json` in this skill's folder | only services the user confirmed | ask once which services they have, offer to save them (below), and never assume one |

## find it

1. Identify the matchup and its current start time from the league's own
   schedule or another reliable, current source. Say which game you found if
   the request was ambiguous.
2. Find who carries it: the national broadcaster, any streaming exclusive,
   and the regional network for the user's teams.
3. Check blackouts. League passes usually black out local and national games;
   say so instead of opening a stream that won't play.
4. Match the carriers against the user's services. An antenna counts for local
   broadcast channels, and some leagues and networks stream certain games free.

## put it on

Open the matching service straight to the game, not its home page. If the user
is signed out, open the sign in page and stop there. Verify playback when you
can and leave the tab open; say clearly if the game hasn't started or you
could not confirm it plays.

If no service the user has carries it, say who does and what it would take,
and stop.

## services.json

```json
{
  "services": ["youtube tv", "peacock"],
  "antenna": true,
  "home_market": "boston"
}
```

`home_market` decides regional networks and blackouts.

## rules

- official sources only. never search for, open or suggest unlicensed streams,
  even when nothing the user has carries the game.
- never buy, start a trial, accept terms or sign in for the user.
- close only tabs you opened that the user doesn't need.
