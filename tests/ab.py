"""Interleaved A/B CPU comparison of two solver files over the same cases.

usage: python3 tests/ab.py A.py B.py [-r R] case.in ...
Prints per-case median CPU of A and B (runs alternate, so drift hits both).
"""
import argparse
import os
import resource
import statistics
import subprocess
import tempfile


def cpu_of(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    subprocess.run(cmd, check=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("-r", type=int, default=11)
    ap.add_argument("-p", default="python3.13")
    ap.add_argument("cases", nargs="+")
    o = ap.parse_args()
    out = os.path.join(tempfile.mkdtemp(), "x.out")
    ta = tb = 0.0
    for c in o.cases:
        ra, rb = [], []
        for _ in range(o.r):
            ra.append(cpu_of([o.p, o.a, c, out]))
            rb.append(cpu_of([o.p, o.b, c, out]))
        ma, mb = statistics.median(ra), statistics.median(rb)
        ta += ma
        tb += mb
        print(f"{os.path.basename(c):20s} A {ma * 1000:7.1f}  B {mb * 1000:7.1f}  B/A {mb / ma:5.2f}")
    print(f"{'TOTAL':20s} A {ta * 1000:7.1f}  B {tb * 1000:7.1f}  B/A {tb / ta:5.2f}")


if __name__ == "__main__":
    main()
