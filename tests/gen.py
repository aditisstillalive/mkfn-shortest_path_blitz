"""Generate test cases shaped like the hidden tests described in RULES.

usage: python3 tests/gen.py <kind> <seed> > case.in
kinds: small, empty, sparse, chain, fan, repeat, ties, grid, many, mixed, max
"""
import random
import sys


def emit(n, edges, queries):
    out = [f"{n} {len(edges)} {len(queries)}"]
    out += [f"{u} {v} {w}" for u, v, w in edges]
    out += [f"{s} {t}" for s, t in queries]
    sys.stdout.write("\n".join(out) + "\n")


def rand_graph(r, n, m, wlo, whi, base=0):
    return [(base + r.randrange(n), base + r.randrange(n), r.randint(wlo, whi)) for _ in range(m)]


def main():
    kind, seed = sys.argv[1], int(sys.argv[2])
    r = random.Random(seed)
    E, Q = [], []
    if kind == "small":
        n = 0
        for _ in range(220):
            k = r.randint(2, 60)
            E += rand_graph(r, k, r.randint(0, 3 * k), 0, r.choice([0, 3, 10**9, 10**12]), n)
            E += [(n + x, n + x, r.randint(0, 5)) for x in range(r.randint(0, 2))]
            for _ in range(r.randint(1, 12)):
                Q.append((n + r.randrange(k), n + r.randrange(k)))
            n += k
    elif kind == "empty":
        n = 1000
        Q = [(r.randrange(n), r.randrange(n)) for _ in range(413)] + [(x, x) for x in r.sample(range(n), 190)]
    elif kind == "sparse":
        n = 15000
        E = rand_graph(r, n, 30000, 0, 10**9)
        src = r.sample(range(n), 2)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(15000)]
    elif kind == "chain":
        n = 20000
        E = [(i, i + 1, r.randint(10**11, 10**12)) for i in range(n - 1)]
        for _ in range(15000):
            a = r.randrange(n - 50); b = a + r.randint(2, 50)
            E.append((a, b, 10**12 * (b - a)))
            E.append((r.randrange(n), r.randrange(n), r.randint(10**11, 10**12)))
        Q = [(r.randrange(3), r.randrange(n)) for _ in range(10001)]
    elif kind == "fan":
        n = 21003
        hub, hub2 = 0, 1
        E = [(hub, 2 + i, r.randint(0, 10**6)) for i in range(15000)]
        E += [(2 + i, 15002 + r.randrange(3000), r.randint(0, 10**6)) for i in range(15000)]
        E += [(15002 + i, hub2, r.randint(0, 10**6)) for i in range(3000)]
        E += [(hub2, 18002 + i, r.randint(0, 10**6)) for i in range(3000)]
        E += rand_graph(r, n, 52120 - len(E), 0, 10**6)
        Q = [(r.choice([hub, hub2]), r.randrange(n)) for _ in range(10001)]
    elif kind == "repeat":
        n = 7500
        E = rand_graph(r, n, 17500, 0, 10**9)
        src = r.sample(range(n), 6)
        pairs = [(r.choice(src), r.randrange(n)) for _ in range(25)]
        Q = [r.choice(pairs) for _ in range(50000)]
    elif kind == "ties":
        side = 100
        n = 12345
        for y in range(side):
            for x in range(side):
                u = y * side + x
                if x + 1 < side: E.append((u, u + 1, r.randint(0, 2)))
                if y + 1 < side: E.append((u, u + side, r.randint(0, 2)))
        E += rand_graph(r, n, 35249 - len(E) - 8, 0, 2)
        E += [(r.randrange(n), r.randrange(n), r.randint(3, 64)) for _ in range(8)]
        src = r.sample(range(n), 3)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(10000)]
    elif kind == "grid":
        side = 110
        n = side * side
        for y in range(side):
            for x in range(side):
                u = y * side + x
                for v in ([u + 1] if x + 1 < side else []) + ([u + side] if y + 1 < side else []):
                    w = r.randint(1, 1000)
                    d = r.random()
                    if d < 0.8: E.append((u, v, w))
                    if d > 0.2: E.append((v, u, w))
        E += [(r.randrange(n), r.randrange(n), r.randint(1000, 27692)) for _ in range(20)]
        src = [0, n - 1, r.randrange(n)]
        Q = [(r.choice(src), r.randrange(n)) for _ in range(10000)]
    elif kind == "many":
        n = 0
        for _ in range(150):
            k = r.randint(40, 200)
            E += rand_graph(r, k, 2 * k, 0, 10**9, n)
            for _ in range(7):
                Q.append((n + r.randrange(k), n + r.randrange(k)))
            n += k
    elif kind == "mixed":
        n = 13003
        E = rand_graph(r, 5000, 12000, 0, 10**12)
        E += [(5000 + i, 5001 + i, r.randint(1, 10**12)) for i in range(4999)]
        E += [(10000, 10001 + i, r.randint(0, 10**9)) for i in range(3002)]
        E += [(r.randrange(5000), 5000 + r.randrange(5000), r.randint(0, 10**12)) for _ in range(20)]
        E += [(5000 + r.randrange(5000), 10000, r.randint(0, 10**12)) for _ in range(20)]
        E += rand_graph(r, n, 27162 - len(E), 0, 10**12)
        src = r.sample(range(n), 3)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(10000)]
    elif kind in ("eq", "zero", "tiny"):  # Dial path: gcd scaling, all-zero, loops/parallels
        n = 3000
        if kind == "eq":
            E = [(u, v, 10**12) for u, v, _ in rand_graph(r, n, 7000, 0, 0)]
        elif kind == "zero":
            E = rand_graph(r, n, 5000, 0, 0)
        else:
            E = rand_graph(r, n, 7000, 0, 3) + [(x, x, r.randint(0, 3)) for x in range(0, n, 7)]
            E += [(u, v, r.randint(0, 3)) for u, v, _ in E[:2000]]
        src = r.sample(range(n), 4)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(3000)] + [(s, s) for s in src]
    elif kind == "dialworst":  # Dial's worst case: long path, sparse distances, top = 255
        n = 25000
        E = [(i, i + 1, r.choice((1, 255))) for i in range(n - 1)]
        Q = [(s, n - 1 - k) for s in range(8) for k in range(10)]
    elif kind == "dialmix":  # Dial hand-off to the heap mid-search, with stale bucket entries
        n = 25000
        E = [(i, i + 1, r.randint(100, 255)) for i in range(n - 1)]
        for _ in range(15000):  # local hops keep distances long and leave stale entries
            u = r.randrange(n - 40)
            E.append((u, u + r.randint(1, 40), r.randint(0, 255)))
            E.append((u + r.randint(1, 40), u, r.randint(0, 255)))
        src = r.sample(range(n), 5)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(4000)]
    elif kind == "max":  # worst plausible: full bounds, many sources, whole reach each
        n = 25000
        E = rand_graph(r, n, 60000, 0, 10**12)
        src = r.sample(range(n), 40)
        Q = [(r.choice(src), r.randrange(n)) for _ in range(50000)]
    else:
        sys.exit("unknown kind")
    emit(n, E, Q)


if __name__ == "__main__":
    main()
