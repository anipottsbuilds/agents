---
name: smart-plugs
description: Read or switch appliances on local Wemo smart plugs (a lamp, a fan, anything that plugs into an outlet), checking each plug's identity and reading its state back. Use when the user asks to turn a named appliance on or off or check it. Pairing, Wi-Fi setup and other smart-home devices are out of scope.
---

# smart plugs

Anything that plugs into an outlet becomes something an agent can switch. This
skill does it over the local network only: no cloud account, password, hub or
background service.

## prerequisites

| needs | check | policy | if unavailable |
| --- | --- | --- | --- |
| Python 3 | `command -v python3` | standard library only, nothing to install | report it; never switch a plug another way |
| a computer on the plugs' local network | `python3 scripts/control.py <plug> status` prints the plug's state and switches nothing | local network only | "confirmed plug not found": say that plug is unreachable from this computer. no cloud route, tunnel or port forward |
| network permission | the same `status` call returns instead of a sandbox denial | the runtime's own approval | ask for approval through the runtime; never work around its sandbox |
| a plug config | `test -f devices.json` in this skill's folder | the plugs the user confirmed, by serial | run `discover` and set it up with the user (below) |

## set up

`python3 scripts/control.py discover` lists every Wemo plug on the network with
its name, serial and address. Ask the user which plug runs which appliance,
then write `devices.json` next to this file:

```json
{
  "network": "192.168.1.0/24",
  "plugs": {
    "lamp": {"serial": "<serial>", "host": "<address>", "load": "desk lamp"},
    "heater": {"serial": "<serial>", "host": "<address>", "load": "space heater", "no_test": true}
  }
}
```

The serial is the identity; the address is only a hint. Mark anything that
heats, or that must not cycle by itself, with `"no_test": true`.

## switch

Resolve the script path relative to this skill's folder.

```sh
python3 scripts/control.py lamp status
python3 scripts/control.py lamp on
python3 scripts/control.py heater off
python3 scripts/control.py lamp test
```

`test` switches off for three seconds and restores the starting state; the
script refuses it for a `no_test` plug. Every switch reads the state back.
Report that as plug state; whether the appliance itself responded takes someone
in the room.

## rules

- switch only the appliance the user named, when they ask. this skill grants no
  standing authority to switch anything unprompted.
- the script checks the plug's serial before switching. never substitute
  another plug that happens to answer.
- read each plug's `load` before switching. if the attached appliance changed,
  confirm what it is first, and never switch a plug for an appliance it no
  longer runs.
- for heaters and other `no_test` loads, use explicit on or off only, with the
  user present and the appliance suited to a switched outlet.
- never reset, rename, pair, change Wi-Fi on, or expose a plug publicly.
