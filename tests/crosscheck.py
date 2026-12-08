#!/usr/bin/env python3
"""
crosscheck.py - development verification for Case Study 104.

Generates random ranking arrays (including duplicates and negatives),
runs the real compiled Java program on each one, and compares the result
with an independent O(n^2) brute-force counter written in Python.

This script is a *testing aid only*. The submitted Java solution never
uses this O(n^2) method; it always uses the Fenwick Tree.

Run from the project root:  python3 tests/crosscheck.py
"""

import random
import subprocess
import sys


def brute_force(arr):
    """Independent O(n^2) reference count of pairs i < j with arr[i] > arr[j]."""
    count = 0
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                count += 1
    return count


def run_java(arr):
    """Executes the compiled program and parses the reported inversion total."""
    stdin_data = f"{len(arr)}\n" + " ".join(map(str, arr)) + "\n"
    proc = subprocess.run(
        ["java", "-cp", "bin", "Main"],
        input=stdin_data,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())
    for line in proc.stdout.splitlines():
        if line.startswith("Total number of inversions = "):
            return int(line.split("=")[1])
    raise RuntimeError("inversion line not found in output")


def main():
    random.seed(104)
    trials = 40
    passed = 0
    print(f"{'trial':>5}  {'n':>4}  {'java':>6}  {'brute':>6}  result")
    print("-" * 40)
    for t in range(1, trials + 1):
        n = random.randint(0, 30)
        lo, hi = random.choice([(-5, 5), (-50, 50), (0, 3), (-10 ** 9, 10 ** 9)])
        arr = [random.randint(lo, hi) for _ in range(n)]
        expected = brute_force(arr)
        got = run_java(arr)
        ok = expected == got
        passed += ok
        if t <= 12 or not ok:
            print(f"{t:>5}  {n:>4}  {got:>6}  {expected:>6}  {'PASS' if ok else 'FAIL'}")
    print("-" * 40)
    print(f"{passed}/{trials} random arrays matched the brute-force count")
    return 0 if passed == trials else 1


if __name__ == "__main__":
    sys.exit(main())
