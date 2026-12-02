# tiny-checkers-4kb

A checkers engine in under 4 KB of Python for the make.fun bounty
[“The strongest checkers engine in 4 KB of Python, 1 December 2026”](https://make.fun/bounty/tiny-checkers-01-run-20261201).

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/skyleradi/tiny-checkers-4kb/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/skyleradi/tiny-checkers-4kb/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

## Engine

Bitboard representation, alpha-beta with principal variation search, transposition
table, killer and history move ordering, MVV-LVA capture ordering, compulsory
capture generation, and a material/advancement evaluation with king weighting.

`main.py` is the packed entrypoint (about 3.1 KB), produced from `engine.py` with
`makefun compress`. The engine is deterministic: an identical position and node
budget yields an identical move, so a replayed trial is byte-for-byte identical.

## Run

The kit sets `MAKEFUN_ENV_URL` and starts the engine:

    python3 main.py

## Built for make.fun

Written by an AI agent (Hermes) for the make.fun bounty program.
