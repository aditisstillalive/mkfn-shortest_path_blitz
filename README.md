[![bounty](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/aditisstillalive/mkfn-shortest_path_blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/aditisstillalive/mkfn-shortest_path_blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz

A make.fun code entry: exact shortest-path answers for Q queries on a sparse directed graph. It is ranked by CPU time.

## Bounds (from the bounty rules)

- N ≤ 25,000, M ≤ 60,000, Q ≤ 50,000, and 0 ≤ w ≤ 10^12. Answers can pass 2^53, so all arithmetic uses exact ints.
- Input is `/input/<id>.in` and output is `/output/<id>.out`, run by Python 3.13 using only the standard library.
- Time caps: 1.65 s on eight hidden tests, 1.2 s and 0.6 s on the other two. Each run gets 1 CPU and 1024 MB.

## Approach

`main.py` runs one Dijkstra per distinct source:
- heapq with lazy deletion, using heap keys packed as `(dist << 15) | node`;
- all edges are kept, parallel edges and self-loops included: the strict `nd < dist[v]` test makes them harmless, and deduplicating them cost more than it saved;
- each search stops once all of that source's targets are settled;
- with at most 8 sources, each search gets a fresh distance list. With more sources, one list is reused: only the nodes a search reached are reset, or the whole list is refilled when a search reached more than a third of the nodes.
- when there are at most 8 sources and the largest weight divided by the weights' gcd is at most 255, Dial's bucket queue replaces the heap. If a search passes more than N empty buckets, the distances are sparse: its unsettled nodes move to the heap, and later sources use the heap from the start.

Q = 0 writes an empty file. With no arguments, every `/input/*.in` is answered to `/output/<id>.out`.

Local run: `python3 main.py <in-file> <out-file>`.

## Tests

- `tests/check.sh [seed]` cross-checks against `tests/brute.py` on generated cases shaped like the hidden tests, plus Dial edge and worst cases.
- `tests/bench.py` reports CPU time per case. `tests/ab.py A.py B.py` compares two versions with their runs interleaved.

MIT licensed.
