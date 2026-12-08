# Inversion Analysis for Rankings — DSA III Case Study 104

A Java console application that counts the **inversions** of a ranking sequence
using a **Fenwick Tree (Binary Indexed Tree)** with coordinate compression,
in `O(n log n)` time and `O(n)` space.

| | |
|---|---|
| Case study | 104 — Inversion Analysis for Rankings |
| Subject | Data Structures and Algorithm — III |
| Course outcome | CO4 |
| Required data structure | Fenwick Tree (Binary Indexed Tree) |
| Language | Java (JDK 8+, developed and tested on JDK 11) |
| Student | Ragini Singh — 150096724023 |
| Batch | B.Tech CSE 2024–2028, Semester V |

---

## 1. What the program does

An **inversion** is a pair of indices `(i, j)` with `i < j` and `arr[i] > arr[j]`.
Equal values are **not** inversions.

The program:

1. reads `n` and then `n` integer ranking values (negatives, zero, duplicates and
   the full 32-bit range are all accepted);
2. performs **coordinate compression** so every value becomes a rank `1..k`;
3. scans the array **from right to left**, asking a Fenwick Tree how many
   already-seen (i.e. right-hand) values are strictly smaller than the current
   value;
4. adds that number to a `long` inversion counter and updates the tree;
5. prints the final total.

---

## 2. Project structure

```
DSA3_FinalExam/
├── src/
│   ├── Main.java            # input validation, compression, scan, output
│   └── FenwickTree.java     # the data structure (update / query / snapshot)
├── bin/                     # compiled .class files (created by javac)
├── tests/
│   ├── inputs/              # tc1 .. tc11 input files
│   ├── outputs/             # the actual console transcripts of those runs
│   ├── bench/Bench.java     # Fenwick vs brute-force timing harness
│   ├── crosscheck.py        # random cross-check against an O(n^2) counter
│   └── run_tests.sh         # compiles and runs every test case
├── screenshots/             # figures used in the report + compile_session.txt
├── docs/
│   ├── Inversion_Analysis_for_Rankings_CaseStudy104.docx
│   ├── Inversion_Analysis_for_Rankings_CaseStudy104.pdf
│   └── benchmark.csv        # measured timings
├── tools/                   # scripts that build the figures and the report
└── README.md
```

---

## 3. Build and run

```bash
# compile
javac -d bin src/FenwickTree.java src/Main.java

# run (interactive)
java -cp bin Main
```

Example session:

```
Enter number of ranking entries (n >= 0): 5

Enter 5 ranking values (space or Enter separated).
Negative numbers, zero and duplicates are all allowed.
  value 1 of 5 : 5
  value 2 of 5 : 3
  value 3 of 5 : 2
  value 4 of 5 : 4
  value 5 of 5 : 1

Input ranking array : [5, 3, 2, 4, 1]
--------------------------------------------------------------
Total number of inversions = 8
--------------------------------------------------------------
```

### Trace mode

`--trace` prints the per-iteration dry run (query result, running total and the
whole BIT array after each update). It reproduces Section 15 of the report:

```bash
printf '5\n5 3 2 4 1\n' | java -cp bin Main --trace
```

### Non-interactive use

```bash
java -cp bin Main < tests/inputs/tc1_normal.txt
```

---

## 4. The algorithm

```
compress values to ranks 1..k        O(n log n)
tree = FenwickTree(k)                O(k)
for i = n-1 down to 0:               n iterations
    smaller = tree.query(rank[i]-1)  O(log k)
    inversions += smaller
    tree.update(rank[i], 1)          O(log k)
```

`query(rank - 1)` is what makes duplicates behave correctly: only ranks
**strictly below** the current rank are counted, so two equal values never form
an inversion.

| Phase | Time |
|---|---|
| Sort + de-duplicate + rank | O(n log n) |
| Fenwick scan (n queries + n updates) | O(n log n) |
| **Total** | **O(n log n)** |
| **Space** | **O(n)** |

Brute force, for comparison, is O(n²) time and O(1) extra space.

---

## 5. Verification

All results below come from actually compiling and running the program; the raw
transcripts are in `tests/outputs/`.

| No. | Input | Expected | Actual | Result |
|----|-------|---------:|-------:|--------|
| 1 | `[5, 3, 2, 4, 1]` | 8 | 8 | PASS |
| 2 | `[1, 2, 3, 4, 5]` | 0 | 0 | PASS |
| 3 | `[5, 4, 3, 2, 1]` | 10 | 10 | PASS |
| 4 | `[2, 2, 1, 1]` | 4 | 4 | PASS |
| 5 | `[7]` | 0 | 0 | PASS |
| 6 | `[]` (n = 0) | 0 | 0 | PASS |
| 7 | `[-3, -1, -2, 0, -5]` | 5 | 5 | PASS |
| 8 | `[4, 4, 4, 4]` | 0 | 0 | PASS |
| 9 | `[2147483647, -2147483648, 0, 2147483647, -2147483648]` | 5 | 5 | PASS |
| 10 | invalid tokens (`abc`, `-2`, `10 x 20 30`) | re-prompt, then 0 | 0 | PASS |
| 11 | 200 000 random values | cross-checked | 9 984 463 842 | PASS |

Additional checks:

```bash
bash tests/run_tests.sh      # compile + all 11 cases
python3 tests/crosscheck.py  # 40 random arrays vs brute force -> 40/40
```

Dry run for `[5, 3, 2, 4, 1]` (identical to the program's `--trace` output):

| i | arr[i] | rank | query | inversions | BIT after update |
|---|-------:|-----:|------:|-----------:|------------------|
| 4 | 1 | 1 | query(0) = 0 | 0 | `[0, 1, 1, 0, 1, 0]` |
| 3 | 4 | 4 | query(3) = 1 | 1 | `[0, 1, 1, 0, 2, 0]` |
| 2 | 2 | 2 | query(1) = 1 | 2 | `[0, 1, 2, 0, 3, 0]` |
| 1 | 3 | 3 | query(2) = 2 | 4 | `[0, 1, 2, 1, 4, 0]` |
| 0 | 5 | 5 | query(4) = 4 | 8 | `[0, 1, 2, 1, 4, 1]` |

The answer is **8**, which is the expected value.

### Measured performance (warm JVM, `tests/bench/Bench.java`)

| n | Fenwick | Brute force |
|---|--------:|------------:|
| 2 000 | 0.2 ms | 1.7 ms |
| 16 000 | 2.0 ms | 103.6 ms |
| 32 000 | 4.3 ms | 402.6 ms |
| 1 000 000 | 198.3 ms | ≈ 6.5 min (extrapolated) |

---

## 6. Why the count is a `long`

The maximum number of inversions is `n(n-1)/2`. For `n = 65 537` this already
exceeds `Integer.MAX_VALUE`, and a run on 200 000 random values reports
`9 984 463 842`. A 32-bit counter would overflow silently, so the accumulator is
a `long`.

---

## 7. Rebuilding the report

The Word and PDF reports are generated from the same content model, so they stay
identical:

```bash
python3 -m venv /tmp/dsavenv
/tmp/dsavenv/bin/pip install python-docx pillow reportlab matplotlib
/tmp/dsavenv/bin/python tools/make_figures.py   # screenshots/fig01..fig21
/tmp/dsavenv/bin/python tools/make_report.py    # docs/*.docx and docs/*.pdf
```

The console figures are renders of the exact bytes captured in
`tests/outputs/`, and the source figures are renders of `src/*.java`.

---

## 8. Notes for the viva

* **Why compress?** The tree is indexed by rank `1..k`; values can be negative,
  sparse or huge, and `k ≤ n` keeps the tree small.
* **Why right to left?** When index `i` is processed the tree holds exactly the
  suffix `arr[i+1..n-1]`, which is precisely what the definition of an inversion
  looks at.
* **Why `query(rank - 1)`?** It excludes equal ranks, so duplicates are not
  counted. With `query(rank)` the array `[2, 2, 1, 1]` would wrongly give 6
  instead of 4.
* **Why a Fenwick Tree and not a prefix array?** A plain prefix array makes one
  operation O(1) and the other O(k); the tree makes both O(log k).
* **Why `i & -i`?** `-i` is the two's-complement negation, so `i & -i` isolates
  the lowest set bit, which is exactly the size of the block that cell `i`
  summarises.

---

## 9. Report

`docs/Inversion_Analysis_for_Rankings_CaseStudy104.docx` and the matching
`.pdf` contain the full academic report: cover page, student information,
draft certificate, acknowledgement, abstract, contents, all technical sections,
21 figures, 21 tables, the complete source listing, test results, dry run,
complexity analysis, comparison with brute force, limitations and references.

> The certificate page is marked **DRAFT FOR INSTITUTIONAL APPROVAL**; the
> institute name, faculty name and submission date appear as bracketed
> placeholders to be filled in by the student.
