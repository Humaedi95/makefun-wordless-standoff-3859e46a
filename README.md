# Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/Humaedi95/makefun-wordless-standoff-3859e46a/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/Humaedi95/makefun-wordless-standoff-3859e46a/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

A wordless high-noon duel on a living-room rug: a round robot vacuum in a
cowboy hat, side brush twitching like a gunslinger's fingers, faces down one
stubborn upright sock — also hatted, arms akimbo, sheriff star pinned on,
sweating but refusing to move. A wall clock strikes twelve, sunlight slants
through the window, and a tumbleweed rolls through the tense empty middle.
No text anywhere in the image; the standoff tells the story.

The picture is painted procedurally by a small hand-written rasterizer
(framebuffer + shapes) and encoded as PNG with `zlib`/`struct` — Python
standard library only, no image libraries.

## Run

```sh
python3 main.py
```

Writes the 1024x768 PNG to `/output/entry.png` (falling back to
`./entry.png` if `/output` is not writable).
