#!/usr/bin/env bash
# run_tests.sh - compiles the project and executes every documented test case,
# comparing the reported inversion count with the expected value.
#
# Usage (from the project root):   bash tests/run_tests.sh

set -u
cd "$(dirname "$0")/.." || exit 1

echo "=== compiling ==="
javac -d bin src/FenwickTree.java src/Main.java || { echo "COMPILATION FAILED"; exit 1; }
echo "compilation OK"
echo

# case-number | input file | expected answer
cases="
1:tc1_normal:8
2:tc2_sorted:0
3:tc3_reverse:10
4:tc4_duplicates:4
5:tc5_single:0
6:tc6_empty:0
7:tc7_negative:5
8:tc8_identical:0
9:tc9_largevalues:5
11:tc11_large_n200k:9984463842
"

pass=0
fail=0
printf "%-4s %-22s %-14s %-14s %s\n" "No." "Input" "Expected" "Actual" "Result"
printf '%.0s-' {1..70}; echo

for row in $cases; do
    num=${row%%:*}
    rest=${row#*:}
    name=${rest%%:*}
    expected=${rest#*:}
    actual=$(java -cp bin Main < "tests/inputs/${name}.txt" 2>&1 \
             | sed -n 's/^Total number of inversions = //p' | tr -d ' \r')
    if [ "$actual" = "$expected" ]; then
        result="PASS"; pass=$((pass + 1))
    else
        result="FAIL"; fail=$((fail + 1))
    fi
    printf "%-4s %-22s %-14s %-14s %s\n" "$num" "$name" "$expected" "$actual" "$result"
done

# case 10: invalid input must be rejected and then accepted
java -cp bin Main < tests/inputs/tc10_invalid.txt > /tmp/tc10.out 2>&1
if grep -q 'is not an integer' /tmp/tc10.out && grep -q 'cannot be negative' /tmp/tc10.out \
   && grep -q 'Total number of inversions = 0' /tmp/tc10.out; then
    printf "%-4s %-22s %-14s %-14s %s\n" "10" "tc10_invalid" "rejected+0" "rejected+0" "PASS"
    pass=$((pass + 1))
else
    printf "%-4s %-22s %-14s %-14s %s\n" "10" "tc10_invalid" "rejected+0" "see output" "FAIL"
    fail=$((fail + 1))
fi

echo
echo "passed: $pass    failed: $fail"
[ "$fail" -eq 0 ]
