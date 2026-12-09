"""CPU timing harness: median user+sys CPU of R runs per case, net of a null run.

usage: python3 tests/bench.py [-r R] [-p python] [-m main.py] case.in ...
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
    ap.add_argument("-r", type=int, default=7)
    ap.add_argument("-p", default="python3.13")
    ap.add_argument("-m", default="main.py")
    ap.add_argument("cases", nargs="+")
    a = ap.parse_args()
    null = statistics.median(cpu_of([a.p, "-c", "pass"]) for _ in range(a.r))
    out = os.path.join(tempfile.mkdtemp(), "x.out")
    total = 0.0
    for c in a.cases:
        t = statistics.median(cpu_of([a.p, a.m, c, out]) for _ in range(a.r)) - null
        total += t
        print(f"{os.path.basename(c):24s} {t * 1000:7.1f} ms")
    print(f"{'TOTAL (net of null)':24s} {total * 1000:7.1f} ms   null={null * 1000:.1f} ms")


if __name__ == "__main__":
    main()
