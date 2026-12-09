"""make.fun Shortest Path Blitz: exact single-source shortest paths, fastest wins.

Reads the one case in /input/<id>.in, writes /output/<id>.out.
Local use: python3 main.py <in-file> <out-file>

Bounds (RULES): N <= 25,000; M <= 60,000; Q <= 50,000; 0 <= w <= 10^12.
Distances can pass 2^53 (largest seen ~1.09e16), so everything stays int.

Design: one Dijkstra per distinct source (heapq, lazy deletion), heap keys
packed as (dist << 15) | node so heapq compares plain ints, early stop once
every target of that source is settled, and a dist reset that touches only
the nodes the search reached.
"""
import os
import sys
from heapq import heappop, heappush

SHIFT = 15  # N <= 25,000 < 2^15
MASK = (1 << SHIFT) - 1
INF = 1 << 62  # > 25,000 * 10^12


def solve(data: bytes) -> str:
    vals = list(map(int, data.split()))
    n, m, q = vals[0], vals[1], vals[2]
    e_end = 3 + 3 * m

    # Adjacency, keeping only the lightest of parallel edges; self-loops never help.
    best: dict[int, int] = {}
    get = best.get
    us = vals[3:e_end:3]
    vs = vals[4:e_end:3]
    ws = vals[5:e_end:3]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            k = u * n + v
            o = get(k)
            if o is None or w < o:
                best[k] = w
    adj: list[list] = [[] for _ in range(n)]
    for k, w in best.items():
        u, v = divmod(k, n)
        adj[u].append((v, w))

    qs = vals[e_end:e_end + 2 * q:2]
    qt = vals[e_end + 1:e_end + 2 * q:2]
    groups: dict[int, list[int]] = {}
    for i, s in enumerate(qs):
        g = groups.get(s)
        if g is None:
            groups[s] = [i]
        else:
            g.append(i)

    out = [0] * q
    dist = [INF] * n
    stamp = [-1] * n  # stamp[t] == sid  <=> t is a pending target of source sid
    for sid, (s, idxs) in enumerate(groups.items()):
        remaining = 0
        for i in idxs:
            t = qt[i]
            if stamp[t] != sid:
                stamp[t] = sid
                remaining += 1
        dist[s] = 0
        h = [s]  # key for (0, s)
        settled = []
        push_settled = settled.append
        while h:
            k = heappop(h)
            d = k >> SHIFT
            u = k & MASK
            if d != dist[u]:
                continue
            push_settled(u)
            if stamp[u] == sid:
                stamp[u] = -1
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(h, (nd << SHIFT) | v)
        for i in idxs:
            d = dist[qt[i]]
            out[i] = d if d != INF else -1
        # Targets never settled (unreachable) keep a stale stamp; sid is unique so harmless.
        for u in settled:
            dist[u] = INF
        for k in h:
            dist[k & MASK] = INF
    return "\n".join(map(str, out)) + "\n"


def main() -> None:
    if len(sys.argv) == 3:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        name = next(f for f in os.listdir("/input") if f.endswith(".in"))
        src = "/input/" + name
        dst = "/output/" + name[:-3] + ".out"
    with open(src, "rb") as f:
        data = f.read()
    res = solve(data)
    with open(dst, "w") as f:
        f.write(res)


if __name__ == "__main__":
    main()
