#!/bin/bash
# Cross-check main.py against tests/brute.py and time it on every case kind.
# usage: tests/check.sh [seed] [python]
set -e
cd "$(dirname "$0")/.."
SEED=${1:-1}
PY=${2:-python3.13}
mkdir -p bench
fail=0
for k in small empty sparse chain fan repeat ties grid many mixed eq zero tiny dialworst dialmix max; do
  f=bench/$k-$SEED
  [ -f $f.in ] || python3 tests/gen.py $k $SEED > $f.in
  [ -f $f.ref ] || python3 tests/brute.py $f.in $f.ref
  t=$( { /usr/bin/time -f "%U+%S %MKB" $PY main.py $f.in $f.out; } 2>&1 )
  if cmp -s <(sed -e '$a\' $f.out) $f.ref; then r=OK; else r=FAIL; fail=1; fi
  printf "%-7s %-4s cpu=%s\n" $k $r "$t"
done
exit $fail
