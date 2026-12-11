"""make.fun Shortest Path Blitz: exact single-source shortest paths, fastest wins.

Reads every /input/<id>.in (the grader mounts one), writes /output/<id>.out.
Local use: python3 main.py <in-file> <out-file>

Bounds (RULES): N <= 25,000; M <= 60,000; Q <= 50,000; 0 <= w <= 10^12.
Distances can pass 2^53 (largest seen ~1.09e16), so everything stays int.

Design: one Dijkstra per distinct source (C heapq, lazy deletion), heap keys
packed as (dist << 15) | node so the heap compares plain ints, early stop once
every target of that source is settled.  A node with exactly one in-edge has
its final distance as soon as its one parent is scanned, so it is scanned at
once from a stack and never enters the heap (chains, fan-out leaves).
Small weights use Dial's buckets; many sources share one reset dist list.
"""
import gc
import os
import sys
from _heapq import heapify, heappop, heappush  # the C core; heapq.py costs ~4 ms to import

SHIFT = 15  # N <= 25,000 < 2^15
MASK = (1 << SHIFT) - 1
INF = 1 << 62  # > 25,000 * 10^12
INF_S = str(INF)  # 19 digits; real answers have at most 17, so text replace is safe
FEW_SOURCES = 8
DIAL_MAX = 255  # use buckets when max weight / gcd <= this
SEP = bytes.maketrans(b" \n", b",,")


class _Ctx:  # what _json.make_scanner reads; plain int/float select its C fast paths
    strict = False
    object_hook = object_pairs_hook = parse_constant = None
    parse_float = float
    parse_int = int


def parse(data: bytes) -> list:
    """All numbers of the input as ints, parsed by the C JSON scanner.

    The fast path needs single spaces/newlines between plain numbers; any
    other layout (tabs, runs of blanks, CR, blank lines, leading zeros) makes
    the scanner raise ValueError and we fall back to a whitespace split."""
    try:
        import _json
        scan = _json.make_scanner(_Ctx)
        return scan("[" + data.rstrip().translate(SEP).decode("ascii") + "]", 0)[0]
    except (ImportError, AttributeError, ValueError, StopIteration):
        return list(map(int, data.split()))


def heap_run(adj, dist, tset, remaining, h, one) -> None:
    """Dijkstra from heap h of packed keys until every target in tset is
    settled or the reach is exhausted.  Nodes settled before h was built must
    not be in h.  one[v] marks nodes with a single in-edge: they are scanned
    straight from a stack when their parent is scanned."""
    stk = []
    spush = stk.append
    spop = stk.pop
    while h:
        k = heappop(h)
        d = k >> SHIFT
        u = k & MASK
        if d != dist[u]:
            continue
        while True:
            if u in tset:
                remaining -= 1
                if not remaining:
                    return
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    if one[v]:
                        spush(v)
                    else:
                        heappush(h, (nd << SHIFT) | v)
            if not stk:
                break
            u = spop()
            d = dist[u]


def dial(n, adj, dist, s, tset, remaining, nb, one) -> bool:
    """Dijkstra with a bucket queue; edge weights here are integers in [0, nb).

    Buckets win when distances are dense (many ties).  When they are sparse
    (e.g. a long path of weight-255 edges) the walk over empty buckets would
    cost up to N * nb steps, so after N empty buckets the search hands its
    unsettled nodes to the heap and returns False (later sources use the heap)."""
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
                if u in tset:
                    remaining -= 1
                    if not remaining:
                        return True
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
                heap_run(adj, dist, tset, remaining, h, one)
                return False
        d += 1
    return True


def solve(data: bytes) -> str:
    vals = parse(data)
    n, m, q = vals[0], vals[1], vals[2]
    if not q:
        return ""
    e_end = 3 + 3 * m
    vs = vals[4:e_end:3]
    ws = vals[5:e_end:3]

    # Adjacency lists of (v, w).  Parallel edges and self-loops are kept: the
    # strict `nd < dist[v]` test makes them harmless, and deduplicating them
    # cost more than it ever saved.
    adj: list[list] = [[] for _ in range(n)]
    for u, p in zip(vals[3:e_end:3], zip(vs, ws)):
        adj[u].append(p)

    qs = vals[e_end:e_end + 2 * q:2]
    qt = vals[e_end + 1:e_end + 2 * q:2]
    sources = dict.fromkeys(qs)
    if len(sources) > FEW_SOURCES:
        return many_sources(n, adj, qs, qt, sources)

    tsets = {s: set() for s in sources}
    adders = {s: ts.add for s, ts in tsets.items()}
    for s, t in zip(qs, qt):
        adders[s](t)

    nb, g = 0, 1
    if m:
        top = max(ws)
        if top > DIAL_MAX:
            from math import gcd
            sg = gcd(*ws[:64])  # a sample's gcd >= the true gcd; 0 if all zero
            if not sg or top // sg <= DIAL_MAX:
                g = gcd(*ws)
                if top // g <= DIAL_MAX:
                    top //= g
                    adj = [[(v, w // g) for v, w in a] for a in adj]
                else:
                    g = 1
        if top <= DIAL_MAX:
            nb = top + 1

    D = {}
    one = None
    for s, ts in tsets.items():
        dist = [INF] * n
        dist[s] = 0
        if nb:
            # Dial's hand-off (rare) runs the heap with no single-in-edge marks.
            if not dial(n, adj, dist, s, ts, len(ts), nb, bytearray(n)):
                nb = 0
        else:
            if one is None:
                # one[v] = 1 iff v has exactly one in-edge (self-loops and
                # parallel edges count, so such nodes simply stay on the heap).
                # A counting loop measured several times cheaper than sort/set tricks.
                indeg = [0] * n
                for v in vs:
                    indeg[v] += 1
                one = bytearray(map((1).__eq__, indeg))
            heap_run(adj, dist, ts, len(ts), [s], one)
        D[s] = dist
    res = list(map(list.__getitem__, map(D.__getitem__, qs), qt))
    if g != 1:
        res = [x * g if x != INF else x for x in res]
    return ("\n".join(map(str, res)) + "\n").replace(INF_S, "-1")


def many_sources(n, adj, qs, qt, sources) -> str:
    """Many sources (usually each in a small component): reuse one dist list
    and reset only the nodes each search reached."""
    groups: dict[int, list[int]] = {s: [] for s in sources}
    for i, s in enumerate(qs):
        groups[s].append(i)
    out = [0] * len(qs)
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
            out[i] = dist[qt[i]]
        # Targets never settled (unreachable) keep a stale stamp; sid is unique so harmless.
        if len(settled) > full_reset:
            dist = [INF] * n  # a big reach: one C-level fill beats the loops below
        else:
            for u in settled:
                dist[u] = INF
            for k in h:
                dist[k & MASK] = INF
    return ("\n".join(map(str, out)) + "\n").replace(INF_S, "-1")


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
