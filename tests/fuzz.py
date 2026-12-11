"""Fuzz main.solve on tiny graphs with <= 8 sources against a plain Dijkstra.

usage: python3 tests/fuzz.py [cases] [seed]
Covers self-loops, parallel edges, weight 0, single-in-edge chains, s = t,
unreachable targets, Dial (small weights, gcd scaling) and the heap path.
"""
import heapq
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main  # noqa: E402


def ref(n, edges, queries):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    out = []
    for s, t in queries:
        dist = {s: 0}
        h = [(0, s)]
        done = set()
        while h:
            d, u = heapq.heappop(h)
            if u in done:
                continue
            done.add(u)
            for v, w in adj[u]:
                if v not in dist or d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(h, (d + w, v))
        out.append(dist.get(t, -1))
    return out


def main_():
    cases = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    r = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
    for c in range(cases):
        n = r.randint(1, 14)
        mode = r.choice(["dial", "gcd", "big", "chain"])
        scale = {"dial": 1, "gcd": r.choice([7, 10**9]), "big": 1, "chain": 1}[mode]
        hi = 10**12 if mode == "big" else r.choice([0, 1, 3, 255])
        edges = []
        if mode == "chain":
            order = list(range(n))
            r.shuffle(order)
            edges = [(order[i], order[i + 1], r.randint(0, 10**12)) for i in range(n - 1)]
        edges += [(r.randrange(n), r.randrange(n), r.randint(0, hi) * scale)
                  for _ in range(r.randint(0, 3 * n))]
        r.shuffle(edges)
        srcs = [r.randrange(n) for _ in range(r.randint(1, 8))]
        queries = [(r.choice(srcs), r.randrange(n)) for _ in range(r.randint(1, 12))]
        text = f"{n} {len(edges)} {len(queries)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges) \
            + "".join(f"{s} {t}\n" for s, t in queries)
        got = list(map(int, main.solve(text.encode()).split()))
        want = ref(n, edges, queries)
        if got != want:
            print("MISMATCH case", c, mode, "\n" + text, "got", got, "want", want)
            sys.exit(1)
    print(f"fuzz OK: {cases} cases")


if __name__ == "__main__":
    main_()
