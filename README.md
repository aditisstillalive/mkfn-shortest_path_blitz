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
- only the lightest of each set of parallel edges is kept, and self-loops are dropped;
- each search stops once all of that source's targets are settled;
- between sources, only the nodes a search reached are reset.

Local run: `python3 main.py <in-file> <out-file>`.

MIT licensed.
