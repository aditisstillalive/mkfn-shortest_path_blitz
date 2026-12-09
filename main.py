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
import gc
import os
import sys
from heapq import heapify, heappop, heappush
from math import gcd

SHIFT = 15  # N <= 25,000 < 2^15
MASK = (1 << SHIFT) - 1
INF = 1 << 62  # > 25,000 * 10^12
FEW_SOURCES = 8
DIAL_MAX = 255  # use buckets when max weight / gcd <= this


def answers(out: list) -> str:
    return "\n".join(map(str, out)) + "\n" if out else ""


def targets_of(n, idxs, qt):
    """Fresh per-source target marks and the count of distinct targets."""
    is_t = bytearray(n)
    remaining = 0
    for i in idxs:
        t = qt[i]
        if not is_t[t]:
            is_t[t] = 1
            remaining += 1
    return is_t, remaining


def heap_run(adj, dist, is_t, remaining, h) -> None:
    """Dijkstra from heap h of packed keys until every target is settled or
    the reach is exhausted.  Nodes settled before h was built must not be in h."""
    while h:
        k = heappop(h)
        d = k >> SHIFT
        u = k & MASK
        if d != dist[u]:
            continue
        if is_t[u]:
            remaining -= 1
            if not remaining:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heappush(h, (nd << SHIFT) | v)


def dial(n, adj, groups, qt, out, nb, g) -> str:
    """Dijkstra with a bucket queue; edge weights here are integers in [0, nb).

    Buckets win when distances are dense (many ties).  When they are sparse
    (e.g. a long path of weight-255 edges) the walk over empty buckets would
    cost up to N * nb steps, so after N empty buckets the search hands its
    unsettled nodes to the heap, and later sources start on the heap."""
    use_heap = False
    for s, idxs in groups.items():
        dist = [INF] * n
        is_t, remaining = targets_of(n, idxs, qt)
        dist[s] = 0
        if use_heap:
            heap_run(adj, dist, is_t, remaining, [s])
        else:
            buckets = [[] for _ in range(nb)]
            buckets[0].append(s)
            pending = 1
            d = 0
            idle = 0
            while pending:
                b = buckets[d % nb]
                if b:
                    while b:  # weight-0 edges append to this same bucket
                        u = b.pop()
                        pending -= 1
                        if dist[u] != d:
                            continue
                        if is_t[u]:
                            remaining -= 1
                            if not remaining:
                                pending = 0
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                dist[v] = nd
                                buckets[nd % nb].append(v)
                                pending += 1
                else:
                    idle += 1
                    if idle > n:
                        # Every node with dist <= d is settled; hand over the rest.
                        h = list({(dist[v] << SHIFT) | v for bk in buckets for v in bk if dist[v] > d})
                        heapify(h)
                        heap_run(adj, dist, is_t, remaining, h)
                        use_heap = True
                        break
                d += 1
        for i in idxs:
            d = dist[qt[i]]
            out[i] = d * g if d != INF else -1
    return answers(out)


def solve(data: bytes) -> str:
    vals = list(map(int, data.split()))
    n, m, q = vals[0], vals[1], vals[2]
    e_end = 3 + 3 * m

    # Adjacency lists of (v, w).  Parallel edges and self-loops are kept: the
    # strict `nd < dist[v]` test makes them harmless, and deduplicating them
    # cost more than it ever saved.
    adj: list[list] = [[] for _ in range(n)]
    for u, p in zip(vals[3:e_end:3], zip(vals[4:e_end:3], vals[5:e_end:3])):
        adj[u].append(p)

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
    if len(groups) <= FEW_SOURCES and m:
        ws = vals[5:e_end:3]
        g = gcd(*ws) or 1
        top = max(ws) // g
        if top <= DIAL_MAX:
            # Small (scaled) weights, e.g. many ties or all-equal weights:
            # Dial's bucket queue, a circular array of top + 1 buckets.
            if g > 1:
                adj = [[(v, w // g) for v, w in a] for a in adj]
            return dial(n, adj, groups, qt, out, top + 1, g)

    if len(groups) <= FEW_SOURCES:
        # Few sources: a fresh dist list per source is cheaper than tracking
        # what to reset.
        for s, idxs in groups.items():
            dist = [INF] * n
            is_t, remaining = targets_of(n, idxs, qt)
            dist[s] = 0
            heap_run(adj, dist, is_t, remaining, [s])
            for i in idxs:
                d = dist[qt[i]]
                out[i] = d if d != INF else -1
        return answers(out)

    # Many sources (usually each in a small component): reuse one dist list
    # and reset only the nodes each search reached.
    dist = [INF] * n
    full_reset = n // 3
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
        if len(settled) > full_reset:
            dist = [INF] * n  # a big reach: one C-level fill beats the loops below
        else:
            for u in settled:
                dist[u] = INF
            for k in h:
                dist[k & MASK] = INF
    return answers(out)


def main() -> None:
    gc.disable()  # only acyclic lists/tuples are built; collection passes are pure cost
    if len(sys.argv) == 3:
        jobs = [(sys.argv[1], sys.argv[2])]
    else:  # the grader mounts one case, but answer every *.in present
        jobs = [("/input/" + f, "/output/" + f[:-3] + ".out")
                for f in sorted(os.listdir("/input")) if f.endswith(".in")]
    for src, dst in jobs:
        with open(src, "rb") as f:
            data = f.read()
        res = solve(data)
        with open(dst, "w") as f:
            f.write(res)


if __name__ == "__main__":
    main()
