"""Independent reference: plain Dijkstra with (dist, node) tuples, all edges kept,
one full search per query pair (cached), no early stop.  Slow but obvious.

usage: python3 tests/brute.py <in-file> <out-file>
"""
import heapq
import sys


def main():
    tok = open(sys.argv[1], "rb").read().split()
    n, m, q = int(tok[0]), int(tok[1]), int(tok[2])
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        adj[int(tok[p])].append((int(tok[p + 1]), int(tok[p + 2])))
        p += 3
    cache = {}
    res = []
    for _ in range(q):
        s, t = int(tok[p]), int(tok[p + 1])
        p += 2
        if s not in cache:
            dist = {s: 0}
            done = set()
            h = [(0, s)]
            while h:
                d, u = heapq.heappop(h)
                if u in done:
                    continue
                done.add(u)
                for v, w in adj[u]:
                    if v not in dist or d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(h, (d + w, v))
            cache[s] = dist
        res.append(str(cache[s].get(t, -1)))
    open(sys.argv[2], "w").write("\n".join(res) + "\n")


if __name__ == "__main__":
    main()
