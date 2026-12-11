"""Fuzz main.solve on tiny graphs with <= 8 sources against a plain Dijkstra.

usage: python3 tests/fuzz.py [cases] [seed]
Covers self-loops, parallel edges, weight 0, single-in-edge chains, s = t,
unreachable targets, Dial (small weights, gcd scaling) and the heap path,
a >= 64-edge all-zero weight prefix followed by heavy edges (gcd sample of
0), and messy whitespace (tabs, runs of blanks, CR, blank lines, leading
blanks, leading zeros) that forces the split fallback in parse().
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


def messy(r, text):
    """Same numbers, odd layout: tabs, blank runs, CR, blank lines, zero pads."""
    out = [r.choice(["", " ", "\n", "\t", "\r\n"])]
    for line in text.split("\n"):
        toks = [r.choice(["", "0", "00"]) + t if r.random() < 0.1 else t for t in line.split()]
        out.append(r.choice([" ", "  ", "\t", " \t"]).join(toks))
        out.append(r.choice(["\n", "\r\n", " \n", "\n\n", "\t\n"]))
    return "".join(out)


def main_():
    cases = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    r = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
    for c in range(cases):
        n = r.randint(1, 14)
        mode = r.choice(["dial", "gcd", "big", "chain", "zeropre"])
        scale = {"dial": 1, "gcd": r.choice([7, 10**9]), "big": 1, "chain": 1, "zeropre": 1}[mode]
        hi = 10**12 if mode == "big" else r.choice([0, 1, 3, 255])
        edges = []
        if mode == "chain":
            order = list(range(n))
            r.shuffle(order)
            edges = [(order[i], order[i + 1], r.randint(0, 10**12)) for i in range(n - 1)]
        edges += [(r.randrange(n), r.randrange(n), r.randint(0, hi) * scale)
                  for _ in range(r.randint(0, 3 * n))]
        r.shuffle(edges)
        if mode == "zeropre":  # first 64+ weights all 0, then heavy ones
            edges = [(r.randrange(n), r.randrange(n), 0) for _ in range(r.randint(64, 80))] \
                + [(r.randrange(n), r.randrange(n), r.choice([256, 300, 10**12]) * r.randint(1, 3))
                   for _ in range(r.randint(1, 3 * n))]
        srcs = [r.randrange(n) for _ in range(r.randint(1, 8))]
        queries = [(r.choice(srcs), r.randrange(n)) for _ in range(r.randint(1, 12))]
        text = f"{n} {len(edges)} {len(queries)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges) \
            + "".join(f"{s} {t}\n" for s, t in queries)
        if r.random() < 0.25:
            text = messy(r, text)
        got = list(map(int, main.solve(text.encode()).split()))
        want = ref(n, edges, queries)
        if got != want:
            print("MISMATCH case", c, mode, "\n" + text, "got", got, "want", want)
            sys.exit(1)
    print(f"fuzz OK: {cases} cases")


if __name__ == "__main__":
    main_()
