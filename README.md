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
- the input is parsed by the C JSON scanner (`_json`), about 20% faster than `split()` plus `int()`. Any other layout (tabs, runs of blanks, CR, blank lines, leading zeros) makes the scanner raise, and parsing falls back to `split()`;
- the C heap (`_heapq`) is used directly, with lazy deletion and heap keys packed as `(dist << 15) | node`. Importing `heapq.py` costs about 4 ms in the grader's image;
- on the heap path, a node with exactly one in-edge is final as soon as its single parent is scanned. It is scanned at once from a stack and never enters the heap; this covers chains and fan-out leaves;
- all edges are kept, parallel edges and self-loops included: the strict `nd < dist[v]` test makes them harmless, and deduplicating them cost more than it saved;
- each search stops once all of that source's targets are settled;
- with at most 8 sources, each search gets a fresh distance list. With more sources, one list is reused: only the nodes a search reached are reset, or the whole list is refilled when a search reached more than a third of the nodes.
- when there are at most 8 sources and the largest weight divided by the weights' gcd is at most 255, Dial's bucket queue replaces the heap. If a search passes more than N empty buckets, the distances are sparse: its unsettled nodes move to the heap, and later sources use the heap from the start.

With at most 8 sources, the answers are gathered by C-level `map` over the per-source distance lists. Unreachable answers are written as -1 by a text replace of the 19-digit infinity, which no real answer can contain because real answers have at most 17 digits.

Q = 0 writes an empty file. With no arguments, every `/input/*.in` is answered to `/output/<id>.out`.

Local run: `python3 main.py <in-file> <out-file>`.

## Tests

- `tests/check.sh [seed]` cross-checks against `tests/brute.py` on generated cases shaped like the hidden tests, plus Dial edge and worst cases.
- `tests/fuzz.py [cases] [seed]` fuzzes the few-source paths on tiny graphs against a plain Dijkstra. The graphs include self-loops, parallel edges, weight 0, shuffled chains and gcd-scaled weights, an all-zero first 64+ weights followed by heavy ones, and messy whitespace.
- `tests/bench.py` reports CPU time per case. `tests/ab.py A.py B.py` compares two versions with their runs interleaved.

MIT licensed.
