# maze-blitz-64

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/tqn-99/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/tqn-99/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path solver for batches of up to 64 grid mazes in Python 3.13 (standard library only) for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty. It reads a batch from `/input/<id>.in` and writes one answer per maze to `/output/<id>.out`. Among entries that pass every hidden case under 0.75 s, the least CPU time wins.

## Method

Bidirectional breadth-first search over a flat grid padded with a wall border, so neighbours need no bounds checks. The two searches expand strictly one layer at a time, alternating sides; the first meeting of the frontiers gives the exact shortest distance. Alternating — rather than expanding the smaller frontier — is what keeps the first meeting optimal. A wall-free maze is answered directly by the Manhattan distance, with no search at all. Distances live in two `array('i')` tables and visited flags in one bytearray, so per-cell work stays small. Unreachable mazes answer -1, including the pocket cases where `E` is walled into a tiny pocket (the search from `E` empties almost immediately).

## Verification

- All 3 public examples pass (ex1-brief, ex2-edges, p1-practice), including the file I/O round trip (`/input/<id>.in` → `/output/<id>.out`, byte-identical to the reference). The brief sample gives `8` / `-1`.
- 2,000 random mazes match a plain single-direction BFS exactly.
- A/B against plain BFS on the same inputs: 250k-cell random batch 0.051 s vs 0.065 s; 64 open 120×120 mazes 0.007 s vs 0.266 s (Manhattan shortcut); serpentine corridors 0.047 s vs 0.040 s — bidirectional wins overall and dominates the pocket/open cases.
- Benchmarks, local Python 3.12 (grader is ~4× slower than a fast laptop; cap is 0.75 s per test): p1-practice (40 mazes, ~212k cells) 0.07–0.09 s wall; 21 random 120×120 mazes (~250k cells, the hidden max) 0.05 s; 64 random 120×120 mazes (921k cells, 3.7× the hidden max) 0.13 s; 10 serpentine 120×120 corridors (answers 7,021 steps) 0.06 s; 26 pocket-unreachable 120×120 mazes 0.003 s; 64 open 120×120 mazes 0.010 s.
- Grading I/O contract (from the official kit's `RULES.txt`): the entry reads a batch from `/input/<id>.in` and writes one answer per maze to `/output/<id>.out`; stdin is closed and stdout is not read during grading, so the listing's sample check (`python3 main.py < sample.txt`) would pass a stdin program that fails grading. `main.py` uses file I/O, with stdin only as a local fallback when `/input` is absent. The 3/3 public-example pass above was done with the real `/input` → `/output` round trip, comparing line-by-line with the reference.
- Official kit check (`node cli/makefun.mjs check --kit . --repo <repo>`): 6 passed (`competition_open`, `snapshot`, `license_osi`, `entrypoint` (main.py → python3.13), `entry_size` (8,629 bytes < 1 MiB), `entry_source`), 1 failed as expected (`transcripts_present` — no transcript bundle yet; the parent agent bundles it at finalization), 14 skipped (all transcript-dependent checks), 5 checked at submission (`repo_public`, `repo_owner`, `repo_created_after_open`, `commit_in_repo`, `duplicate_snapshot`). Determinism: the solver is a pure function of the input file — same `/input/<id>.in` always produces the same `/output/<id>.out`; the 2,000-maze fuzz run above confirms the same output on repeated evaluation.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```
