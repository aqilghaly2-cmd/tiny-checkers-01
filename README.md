# Tiny Checkers

An English draughts (checkers) engine in a single Python file of
4,082 bytes, written for make.fun's Tiny Checkers bounty. It plays
through the env's HTTP protocol: POST /game for the position,
POST /move with the chosen move.

## How it plays

- Full rules move generation on the 32 dark squares: compulsory
  captures, multi-jumps with immediate removal, men capture forward
  only, short kings, crowning ends the move.
- Negamax alpha-beta search with a transposition table (exact /
  lower / upper bounds, TT move ordered first) and iterative
  deepening under a fixed node budget that grows with the game
  number. No clock is ever read, so play is deterministic and
  replays byte-for-byte.
- Captures are searched past the depth horizon (capture
  quiescence), and the 40-ply no-capture draw rule is modelled in
  the search, so the engine stops shuffling when it is ahead.
- Leaf evaluation: man 100 with advancement, a home-rank guard and
  a file-centre term; king 175; a mobility term (difference in
  quiet move counts); and an endgame press that rewards trading
  pieces off while ahead.

Python 3.13, standard library only. MIT licensed.

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/aqilghaly2-cmd/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/aqilghaly2-cmd/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
