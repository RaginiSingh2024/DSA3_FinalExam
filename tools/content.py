"""
content.py - the complete Case Study 104 report, written once for both formats.

The same function renders to Word and to PDF; counters guarantee that the
figure and table numbers are identical in both. Cross references such as
{fig:tc1} are resolved from the numbering collected in the first pass.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "screenshots")

FIG = re.compile(r"\{fig:([a-z0-9_]+)\}")
TAB = re.compile(r"\{tab:([a-z0-9_]+)\}")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def nlines(rel):
    return len(read(rel).rstrip("\n").split("\n"))


class Content:
    def __init__(self, renderer, meta=None):
        self.r = renderer
        self.figs = []          # (number, name, caption)
        self.tabs = []          # (number, name, caption)
        self.headings = []      # (level, text)
        meta = meta or {}
        self.figmap = dict(meta.get("figmap", {}))
        self.tabmap = dict(meta.get("tabmap", {}))
        self.fig_list = meta.get("figs", [])
        self.tab_list = meta.get("tabs", [])
        self.heading_list = meta.get("headings", [])

    # ------------------------------------------------------------ helpers --
    def T(self, text):
        text = FIG.sub(lambda m: "Figure %d" % self.figmap.get(m.group(1), 0), text)
        text = TAB.sub(lambda m: "Table %d" % self.tabmap.get(m.group(1), 0), text)
        return text

    def p(self, text, **kw):
        self.r.p(self.T(text), **kw)

    def bullets(self, items):
        self.r.bullets([self.T(i) for i in items])

    def numbered(self, items):
        self.r.numbered([self.T(i) for i in items])

    def h1(self, text):
        self.headings.append((0, text))
        self.r.h1(text)

    def h2(self, text):
        self.headings.append((1, text))
        self.r.h2(text)

    def fig(self, name, filename, caption, width_cm=14.2):
        number = len(self.figs) + 1
        self.figs.append((number, name, caption))
        self.figmap[name] = number
        self.r.figure(os.path.join(SHOTS, filename), "Figure %d: %s" % (number, caption),
                      width_cm)

    def table(self, name, caption, headers, rows, widths=None, note=None):
        number = len(self.tabs) + 1
        self.tabs.append((number, name, caption))
        self.tabmap[name] = number
        self.r.table("Table %d: %s" % (number, caption), headers,
                     [[self.T(str(c)) for c in row] for row in rows],
                     widths=widths, note=self.T(note) if note else None)

    # -------------------------------------------------------------- build --
    def build(self, toc_pages=None):
        toc_pages = toc_pages or {}
        r = self.r

        # ================================ COVER ============================
        r.cover([
            ("A CASE STUDY REPORT", 13, True, 0, False),
            ("on", 11, False, 6, True),
            ("", 10, False, 4, False),
            ("INVERSION ANALYSIS FOR RANKINGS", 22, True, 10, False),
            ("Using a Fenwick Tree (Binary Indexed Tree)", 14, False, 8, True),
            ("", 11, False, 14, False),
            ("Case Study No. 104", 13, True, 10, False),
            ("Course Outcome: CO4", 12, False, 6, False),
            ("Subject: Data Structures and Algorithm - III", 12, False, 4, False),
            ("", 11, False, 22, False),
            ("Submitted by", 11, False, 8, True),
            ("RAGINI SINGH", 16, True, 6, False),
            ("Roll Number: 150096724023", 12, False, 4, False),
            ("B.Tech Computer Science and Engineering", 12, False, 4, False),
            ("Batch 2024 - 2028  |  Semester V", 12, False, 4, False),
        ])
        r.rule("")
        r.rule("Department of Computer Science and Engineering", 12)
        r.rule("[Name of the Institute / University]", 13)
        r.rule("[Institute address]", 10)
        r.rule("")
        r.rule("Academic Session 2026 - 2027", 12)
        r.rule("Submitted on: ____ / ____ / 2026", 11)

        # ---------------------------- info page ---------------------------
        r.start_front_matter()
        r.h1("Student and Project Information")
        self.table("info", "Project identification and student details",
                   ["Field", "Details"],
                   [["Case study number", "104"],
                    ["Project title", "Inversion Analysis for Rankings"],
                    ["Subject", "Data Structures and Algorithm - III"],
                    ["Course outcome addressed", "CO4"],
                    ["Required data structure", "Fenwick Tree (Binary Indexed Tree)"],
                    ["Programming language", "Java (JDK 11, standard library only)"],
                    ["Paradigm", "Console-based application"],
                    ["Student name", "Ragini Singh"],
                    ["Roll number", "150096724023"],
                    ["Programme", "B.Tech Computer Science and Engineering"],
                    ["Batch", "2024 - 2028"],
                    ["Semester", "V"],
                    ["Faculty guide", "[Name of faculty guide]"],
                    ["Institute", "[Name of the Institute / University]"],
                    ["Date of submission", "[DD / MM / YYYY]"]],
                   widths=[4.0, 8.0])
        self.p("This report documents the design, implementation, testing and analysis of a "
               "Java application that counts the inversions present in a ranking sequence. "
               "The solution uses coordinate compression together with a Fenwick Tree so that "
               "the result is obtained in O(n log n) time instead of the O(n^2) time taken by "
               "the straightforward nested-loop method.")

        # ---------------------------- certificate -------------------------
        r.h1("Certificate")
        self.p("**DRAFT FOR INSTITUTIONAL APPROVAL**", center=True)
        self.p("This certificate page is a template prepared by the student for submission "
               "and is **not yet signed or issued by the institute**. It must be approved, "
               "signed and stamped by the faculty guide and the Head of the Department "
               "before the report is accepted.")
        r.rule("")
        r.rule("This is to certify that the case study report entitled", 12)
        r.rule("INVERSION ANALYSIS FOR RANKINGS", 14)
        r.rule("submitted by Ms. Ragini Singh, Roll Number 150096724023, a student of "
               "B.Tech Computer Science and Engineering (Batch 2024-2028, Semester V), "
               "is a bonafide record of the work carried out by her under my supervision.",
               11.5)
        r.rule("")
        r.rule("The work has been examined and is found satisfactory in partial fulfilment "
               "of the requirements of the course Data Structures and Algorithm - III "
               "for the award of the degree.", 11.5)
        r.rule("")
        r.rule("")
        self.table("cert", "Certification signatures",
                   ["Faculty Guide", "Head of Department", "External Examiner"],
                   [["\n\nSignature: ____________\nName: ______________\nDate: ______________",
                     "\n\nSignature: ____________\nName: ______________\nDate: ______________",
                     "\n\nSignature: ____________\nName: ______________\nDate: ______________"]],
                   widths=[1, 1, 1])

        # --------------------------- acknowledgement ----------------------
        r.h1("Acknowledgement")
        self.p("I would like to express my sincere gratitude to my faculty guide for the "
               "continuous guidance, suggestions and encouragement offered throughout this "
               "case study. The clarity with which the concepts of arrays, prefix sums and "
               "the Fenwick Tree were explained in class made it possible to build this "
               "project independently.")
        self.p("I am thankful to the Head of the Department of Computer Science and "
               "Engineering and to all the faculty members of the department for providing "
               "the academic environment and the laboratory facilities needed for this work.")
        self.p("I also thank my classmates for the discussion and peer review that helped me "
               "check the correctness of the manual dry run and the edge cases, and my "
               "family for their constant support.")
        self.p("Finally, I acknowledge the authors of the textbooks, papers and online "
               "references listed at the end of this report, whose material shaped my "
               "understanding of the Fenwick Tree.")
        r.rule("")
        r.rule("Ragini Singh", 12)
        r.rule("Roll Number: 150096724023", 11)

        # ----------------------------- abstract ---------------------------
        r.h1("Abstract")
        self.p("Ranking data is everywhere: contest scoreboards, sports league tables, "
               "student merit lists, product rating lists and recommendation outputs. A "
               "ranking is said to be perfectly ordered when it is sorted. The number of "
               "inversions of a sequence - the number of pairs whose relative order is "
               "reversed - is a single number that measures how far that sequence is from "
               "being sorted. It is used as a similarity measure between two rankings, as "
               "an indicator of noise in a ranking model, and as an intermediate step in "
               "several classical problems such as counting smaller numbers to the right.")
        self.p("This case study develops a Java console application that computes the total "
               "number of inversions of a ranking sequence. A pair of indices (i, j) is an "
               "inversion when i < j and arr[i] > arr[j]; equal values are deliberately not "
               "counted. The input may contain negative numbers, zero, very large integers "
               "and duplicates. The sequence is first transformed by coordinate compression "
               "into ranks 1..k, which keeps the comparison order but removes gaps and "
               "negative values. A Fenwick Tree, a compact array-based structure for prefix "
               "sums, then stores how many times each rank has already been seen. The array "
               "is scanned from right to left; for each element the tree is queried with "
               "query(rank - 1) to obtain the number of strictly smaller values already "
               "seen to its right, and that quantity is added to the inversion count. The "
               "tree is then updated at the current rank. Because each element costs one "
               "query and one update of O(log n), the complete algorithm runs in O(n log n) "
               "time and O(n) space, compared with O(n^2) time for the nested-loop method.")
        self.p("The implementation is verified against five specified test cases and six "
               "additional edge cases covering empty input, all-equal values, negative "
               "numbers, extreme 32-bit values and invalid keystrokes, and is cross-checked "
               "against an independent brute-force counter on forty random arrays. The "
               "program also reproduces the manual dry run for the sequence [5, 3, 2, 4, 1] "
               "and reports 8 inversions. On one million random rankings the Fenwick Tree "
               "completes in about 0.2 seconds, whereas the nested-loop method needs roughly "
               "eight minutes by extrapolation. The study concludes that the Fenwick Tree "
               "is the appropriate data structure whenever the inversion count of a large "
               "ranking sequence has to be computed repeatedly or quickly.")
        self.p("**Keywords:** inversion count, Fenwick Tree, Binary Indexed Tree, coordinate "
               "compression, rankings, prefix sums, complexity analysis.")

        # ------------------------------ TOC -------------------------------
        r.h1("Table of Contents")
        entries = [(0, "Student and Project Information", toc_pages.get("Student and Project Information", 2)),
                   (0, "Certificate", toc_pages.get("Certificate", 3)),
                   (0, "Acknowledgement", toc_pages.get("Acknowledgement", 4)),
                   (0, "Abstract", toc_pages.get("Abstract", 5)),
                   (0, "List of Tables", toc_pages.get("List of Tables", 7)),
                   (0, "List of Figures", toc_pages.get("List of Figures", 8))]
        entries += [(lvl, text, toc_pages.get(text, "")) for lvl, text in self.heading_list
                    if text not in ("Student and Project Information", "Certificate",
                                    "Acknowledgement", "Abstract", "Table of Contents")]
        r.toc(entries)

        # -------------------------- list of tables ------------------------
        r.h1("List of Tables")
        for number, name, caption in self.tab_list:
            r.p("Table %d: %s" % (number, caption))

        r.h1("List of Figures")
        for number, name, caption in self.fig_list:
            r.p("Figure %d: %s" % (number, caption))

        # =========================== 1. INTRODUCTION ======================
        self.h1("1. Introduction")
        self.p("A ranking is an ordered list in which each item is placed according to some "
               "measure of performance, preference or strength. When a new ranking is "
               "produced - by a judge, by a rating model or by a recommendation system - we "
               "often need a quantitative answer to a simple question: how different is this "
               "ranking from a perfectly sorted one? The number of inversions answers "
               "exactly that question.")
        self.h2("1.1 Background")
        self.p("An inversion of a sequence is a pair of positions that appear in the wrong "
               "order. If a sequence contains no inversion at all then it is sorted in "
               "non-decreasing order. If every possible pair is inverted then the sequence "
               "is sorted in decreasing order and contains n(n-1)/2 inversions, which is the "
               "maximum possible. Every other sequence lies between these two extremes, so "
               "the inversion count behaves like a distance from sortedness.")
        self.p("Counting inversions is a classical problem in algorithm design. It appears "
               "in the analysis of sorting algorithms, in the Kendall tau distance between "
               "two rankings, in competitive-programming problems that ask how many smaller "
               "elements lie to the right of each element, and in the study of how much a "
               "ranking has changed between two observations.")
        self.h2("1.2 Motivation for the Case Study")
        self.p("A sports analyst who maintains league tables wants to know how volatile a "
               "week's ranking is. If the current ranking is compared with the previous one, "
               "a large inversion count means many teams have overtaken each other, while a "
               "small count means the order is essentially stable. Computing this number by "
               "comparing every pair of positions takes time proportional to the square of "
               "the number of teams. For a small league that is irrelevant, but the same "
               "computation is performed on lists of hundreds of thousands of items in "
               "search engines, competition leaderboards and data-analysis pipelines, where "
               "the quadratic method becomes unusable. The Fenwick Tree reduces the cost to "
               "O(n log n) while using only linear memory, which is the practical reason for "
               "this case study.")
        self.h2("1.3 Structure of the Report")
        self.p("Sections 2 to 5 state the problem, the objectives, the scope and the "
               "environment. Section 6 lists the concepts used and Sections 7 and 8 explain "
               "the two central ideas, the Fenwick Tree and coordinate compression. Sections "
               "9 to 12 present the algorithm, the pseudocode, the flowchart and the complete "
               "Java source code. Sections 13 to 15 provide the execution evidence, the test "
               "cases and a full manual dry run. Sections 16 to 18 analyse the complexity, "
               "justify the chosen data structure and compare it with the brute-force "
               "approach. Sections 19 to 21 record the limitations, the conclusion and the "
               "references.")

        # ========================= 2. PROBLEM STATEMENT ===================
        self.h1("2. Problem Statement")
        self.h2("2.1 Formal Definition")
        self.p("Given an array arr of n integers, an inversion is a pair of indices (i, j) "
               "such that **i < j and arr[i] > arr[j]**. The task is to compute the total "
               "number of such pairs. Because the condition uses a strict inequality, two "
               "equal values never form an inversion, and a pair is counted exactly once, "
               "with the smaller index written first.")
        self.p("Formally, if we define the indicator")
        r.code("I(i, j) = 1   if  i < j  and  arr[i] > arr[j]\n"
               "         = 0   otherwise\n\n"
               "then the answer is   inv(arr) = SUM over 0 <= i < j < n  of  I(i, j)")
        self.h2("2.2 Input and Output Specification")
        self.table("io", "Input and output specification of the program",
                   ["Item", "Specification"],
                   [["Input 1", "n, the number of ranking entries (0 <= n <= 1,000,000)"],
                    ["Input 2", "n integer values, separated by spaces or newlines"],
                    ["Value range", "Any 32-bit signed integer, including negatives, zero and duplicates"],
                    ["Output", "A single line reporting the total number of inversions"],
                    ["Data type of the answer", "long (64-bit) - the maximum value n(n-1)/2 exceeds int for n >= 65537"]],
                   widths=[3.4, 9.6])
        self.h2("2.3 Constraints and Edge Cases Considered")
        self.bullets([
            "**Empty input (n = 0):** the array has no pairs at all, so the answer must be 0 and the program must not fail.",
            "**Single element (n = 1):** no pair exists, so the answer must be 0.",
            "**Already sorted array:** the answer must be 0, because no pair is out of order.",
            "**Reverse sorted array:** the answer must be n(n-1)/2, which is the maximum.",
            "**Duplicate values:** equal values must not be counted, so the required comparison is strict.",
            "**Negative and zero values:** these must be handled exactly like positive values, which is why coordinate compression is used.",
            "**Extreme 32-bit values:** Integer.MIN_VALUE and Integer.MAX_VALUE must not cause arithmetic overflow during comparison.",
            "**Large answers:** the count must be stored in long, because the total can exceed Integer.MAX_VALUE.",
            "**Invalid keystrokes:** letters or negative sizes must be rejected with a message instead of terminating the program.",
        ])

        # ============================ 3. OBJECTIVES =======================
        self.h1("3. Objectives")
        self.numbered([
            "**Accept a ranking sequence interactively** from the user, allowing positive numbers, negative numbers, zero and duplicate values.",
            "**Apply coordinate compression** so that arbitrary integer values become compact ranks 1..k while preserving their relative order.",
            "**Implement a Fenwick Tree from scratch**, including the update and prefix-query operations, without using any built-in inversion-counting or order-statistics library.",
            "**Scan the ranking from right to left** and, for every element, query the tree for the number of strictly smaller elements already seen.",
            "**Accumulate the inversion count in a long variable** to prevent integer overflow on large inputs.",
            "**Display the final total** in a clear, readable console format.",
            "**Validate the solution** with the specified test cases plus edge cases, and prove the manual dry run for [5, 3, 2, 4, 1].",
            "**Analyse the time and space complexity** of the solution and justify the choice of data structure against the brute-force alternative.",
        ])

        # ============================== 4. SCOPE ==========================
        self.h1("4. Scope of the Project")
        self.h2("4.1 In Scope")
        self.bullets([
            "A console-based Java program that reads one ranking sequence and prints its inversion count.",
            "Coordinate compression using sorting, duplicate removal and binary search.",
            "A Fenwick Tree implemented from scratch in a separate, reusable class.",
            "Handling of negative values, zero, duplicates, single-element arrays and empty arrays.",
            "Input validation with re-prompting for non-numeric or negative input.",
            "An optional trace mode (--trace) that prints the state of the tree after every element, used for the manual dry run.",
            "Testing against eleven documented cases and cross-checking with an independent brute-force implementation on random arrays.",
        ])
        self.h2("4.2 Out of Scope")
        self.bullets([
            "Comparison of two different rankings (Kendall tau distance between two arrays); the program analyses a single sequence.",
            "Graphical user interface, web front end or database storage.",
            "Multi-threaded or distributed processing of very large files.",
            "Reporting the positions of individual inversions; only the total is required.",
            "Sorting the array itself, which is a different problem with a different answer.",
        ])

        # ================== 5. SOFTWARE AND HARDWARE ======================
        self.h1("5. Software and Hardware Requirements")
        self.h2("5.1 Software Requirements")
        self.table("software", "Software requirements",
                   ["Component", "Requirement", "Used in this project"],
                   [["Operating system", "Windows, Linux or macOS", "macOS (Darwin), 64-bit"],
                    ["Java Development Kit", "JDK 8 or later", "OpenJDK / Oracle JDK 11.0.24"],
                    ["Compiler", "javac", "javac 11.0.24"],
                    ["Runtime", "java (JVM)", "Java SE 11 HotSpot VM, 64-bit"],
                    ["Libraries", "Java standard library only", "java.util.Arrays, java.util.Scanner"],
                    ["Editor / IDE", "Any text editor or IDE", "IntelliJ IDEA / VS Code / terminal"],
                    ["Report tools", "Word processor", "Microsoft Word / LibreOffice Writer"]],
                   widths=[3.4, 4.6, 5.0])
        self.h2("5.2 Hardware Requirements")
        self.table("hardware", "Minimum and recommended hardware",
                   ["Component", "Minimum", "Recommended"],
                   [["Processor", "1 GHz dual-core", "2 GHz quad-core or better"],
                    ["RAM", "2 GB", "4 GB or more"],
                    ["Free disk space", "200 MB", "1 GB"],
                    ["Display", "1024 x 768", "1920 x 1080"],
                    ["Input", "Keyboard", "Keyboard"]],
                   widths=[3.4, 3.6, 4.2],
                   note="The program itself needs less than 32 MB of heap for one million values; "
                        "modern hardware is far above the minimum.")

        # ========================== 6. CONCEPTS USED ======================
        self.h1("6. Concepts Used")
        self.p("The solution combines a small number of well-understood ideas. Each concept "
               "below contributes one specific part of the algorithm.")
        self.table("concepts", "Data structures and algorithmic concepts used",
                   ["Concept", "Role in this project", "Complexity"],
                   [["Array", "Stores the ranking and the compressed ranks", "O(n) space"],
                    ["Sorting (Arrays.sort)", "Produces the ordered list of distinct values for compression", "O(n log n)"],
                    ["Duplicate removal", "Keeps one entry per distinct value so equal values share a rank", "O(n)"],
                    ["Binary search", "Finds the rank of a value inside the distinct array", "O(log n) per lookup"],
                    ["Coordinate compression", "Maps arbitrary integers to ranks 1..k", "O(n log n)"],
                    ["Prefix sums", "The quantity the Fenwick Tree maintains", "O(n) by array, O(log n) by tree"],
                    ["Fenwick Tree (BIT)", "Dynamic prefix sums over the rank frequencies", "O(log n) per operation"],
                    ["lowbit trick (i & -i)", "Moves between a cell and the cells that cover it", "O(1)"],
                    ["64-bit arithmetic", "Holds the inversion count without overflow", "O(1) per addition"],
                    ["Asymptotic analysis", "Compares O(n log n) with O(n^2)", "Theory"]],
                   widths=[3.3, 7.2, 2.7])
        self.h2("6.1 Arrays and In-Place Frequency Storage")
        self.p("The ranking itself is stored in a plain int array. The Fenwick Tree is also an "
               "array of integers, but each cell holds a sum rather than a single element. This "
               "is what makes the structure compact: no pointers, no objects per node, and "
               "excellent cache behaviour.")
        self.h2("6.2 Sorting and Binary Search")
        self.p("Sorting the values is the cheapest way to discover their relative order. Once "
               "the distinct values are held in a sorted array, the rank of any value is simply "
               "its position in that array plus one. Java's Arrays.sort uses a dual-pivot "
               "quicksort for primitives with O(n log n) average time, and Arrays.binarySearch "
               "locates a value in O(log n) comparisons.")
        self.h2("6.3 Prefix Sums and Why a Tree Is Needed")
        self.p("A prefix sum answers the question 'how many values of rank <= k have been seen "
               "so far?' in O(1) time if the frequency array is scanned directly, but updating "
               "a single frequency then costs O(k) because every later prefix sum changes. The "
               "Fenwick Tree balances the two operations, giving O(log n) for both, which is "
               "exactly what the right-to-left scan needs.")
        self.h2("6.4 64-bit Arithmetic")
        self.p("For n elements the maximum possible number of inversions is n(n-1)/2. For "
               "n = 65,537 this value equals 2,147,516,416, which is larger than "
               "Integer.MAX_VALUE = 2,147,483,647. A 32-bit counter would therefore silently "
               "overflow and report a wrong answer. Using long for the counter removes the "
               "risk; the largest value a long can hold is far beyond any realistic ranking "
               "size.")

        # ===================== 7. FENWICK TREE ============================
        self.h1("7. Fenwick Tree Explanation")
        self.p("A Fenwick Tree, also called a Binary Indexed Tree (BIT), was introduced by "
               "Peter M. Fenwick in 1994. It maintains prefix sums of an array of numbers under "
               "point updates in O(log n) time using exactly n extra cells. The structure is "
               "remarkable because it needs no pointers and no recursion: the movement between "
               "cells is computed from the binary representation of the index.")
        self.h2("7.1 Structure and the lowbit Idea")
        self.p("The tree is stored in an array tree[1..n] and is 1-indexed. Cell i is "
               "responsible for the block of positions that ends at i and has length equal to "
               "the lowest set bit of i, written lowbit(i) = i & -i. For example, cell 6 "
               "(binary 110) has lowbit 2, so tree[6] covers positions 5 and 6; cell 8 "
               "(binary 1000) has lowbit 8, so tree[8] covers positions 1 to 8. "
               "{fig:fenwick_structure} shows the coverage of all eight cells for n = 8.")
        self.fig("fenwick_structure", "fig20_fenwick_structure.png",
                 "Coverage of each cell of a Fenwick Tree for n = 8. The number inside a bar "
                 "is lowbit(i), the count of array positions that the cell summarises.",
                 width_cm=14.5)
        self.table("lowbit", "Blocks covered by the Fenwick Tree cells for n = 8",
                   ["Index i", "Binary", "lowbit(i) = i & -i", "Covered positions", "Meaning"],
                   [["1", "001", "1", "1", "tree[1] = a1"],
                    ["2", "010", "2", "1 - 2", "tree[2] = a1 + a2"],
                    ["3", "011", "1", "3", "tree[3] = a3"],
                    ["4", "100", "4", "1 - 4", "tree[4] = a1 + a2 + a3 + a4"],
                    ["5", "101", "1", "5", "tree[5] = a5"],
                    ["6", "110", "2", "5 - 6", "tree[6] = a5 + a6"],
                    ["7", "111", "1", "7", "tree[7] = a7"],
                    ["8", "1000", "8", "1 - 8", "tree[8] = a1 + ... + a8"]],
                   widths=[1.6, 1.8, 3.2, 3.4, 5.0])
        self.h2("7.2 The update Operation")
        self.p("update(index, delta) adds delta to the frequency at position index and then "
               "repairs every cell whose block contains that position. The next cell to repair "
               "is found by adding the lowbit: i = i + (i & -i). The loop stops when the index "
               "passes n.")
        r.code("void update(int index, int delta) {\n"
               "    for (int i = index; i <= size; i += i & -i) {\n"
               "        tree[i] += delta;\n"
               "    }\n"
               "}")
        self.p("For n = 8, update(3, 1) touches cells 3, 4 and 8, because 3 + 1 = 4 and "
               "4 + 4 = 8. Only three cells change, not eight, which is the entire point of "
               "the structure. In the worst case the number of updated cells is the number of "
               "bits needed to represent n, that is O(log n).")
        self.table("update_trace", "Cells visited by update(3, 1) when n = 8",
                   ["Step", "i", "lowbit(i)", "Action", "Next i"],
                   [["1", "3", "1", "tree[3] += 1", "3 + 1 = 4"],
                    ["2", "4", "4", "tree[4] += 1", "4 + 4 = 8"],
                    ["3", "8", "8", "tree[8] += 1", "8 + 8 = 16 > 8, stop"]],
                   widths=[1.6, 1.2, 2.2, 4.4, 4.6])
        self.h2("7.3 The query Operation")
        self.p("query(index) returns the sum of frequencies at positions 1 to index. It walks "
               "backwards by subtracting the lowbit: i = i - (i & -i). Each step adds the "
               "block sum stored at i and jumps to the cell just before that block, so the "
               "answer is assembled from O(log n) disjoint blocks.")
        r.code("long query(int index) {\n"
               "    long sum = 0;\n"
               "    for (int i = index; i > 0; i -= i & -i) {\n"
               "        sum += tree[i];\n"
               "    }\n"
               "    return sum;\n"
               "}")
        self.table("query_trace", "Cells visited by query(5) when n = 8",
                   ["Step", "i", "lowbit(i)", "tree[i] covers", "Running sum", "Next i"],
                   [["1", "5", "1", "a5", "0 + tree[5]", "5 - 1 = 4"],
                    ["2", "4", "4", "a1 - a4", "tree[5] + tree[4]", "4 - 4 = 0, stop"]],
                   widths=[1.4, 1.1, 2.1, 3.2, 3.6, 3.6])
        self.h2("7.4 Why the Tree Is 1-Indexed")
        self.p("The lowbit trick needs a non-zero index, because lowbit(0) = 0 would create an "
               "infinite loop. Index 0 is therefore reserved as a sentinel and never used. "
               "Because of that, query(0) is a legitimate question with the answer 0, which is "
               "exactly what the inversion algorithm needs for the smallest rank.")
        self.h2("7.5 Complexity of the Fenwick Operations")
        self.table("fenwick_ops", "Cost of each Fenwick Tree operation",
                   ["Operation", "Meaning", "Time", "Space"],
                   [["constructor(k)", "Allocate and zero k cells", "O(k)", "O(k)"],
                    ["update(i, delta)", "Add delta at rank i and repair covering cells", "O(log k)", "O(1)"],
                    ["query(i)", "Sum of frequencies at ranks 1..i", "O(log k)", "O(1)"],
                    ["snapshot()", "Copy the tree for the trace output", "O(k)", "O(k)"]],
                   widths=[3.4, 6.4, 2.4, 2.0])

        # ===================== 8. COORDINATE COMPRESSION ==================
        self.h1("8. Coordinate Compression")
        self.h2("8.1 Why Compression Is Necessary")
        self.p("The Fenwick Tree is indexed by rank, not by value. If the input contained the "
               "values 1, 1000 and 1,000,000, a tree large enough to be indexed by the values "
               "themselves would need a million cells to store three numbers. Negative values "
               "cannot be used as indices at all. Coordinate compression solves both problems "
               "by replacing every value with its position in the sorted list of distinct "
               "values. The result is a rank in the range 1..k, where k is the number of "
               "distinct values and never exceeds n.")
        self.h2("8.2 Procedure")
        self.numbered([
            "Copy the input array and sort the copy in non-decreasing order.",
            "Remove consecutive duplicates in place, producing the array of distinct values.",
            "For every original element, find its position in the distinct array with binary search and add 1 to obtain a 1-based rank.",
            "Use the ranks instead of the values for every Fenwick operation.",
        ])
        self.p("Compression is order preserving: for any two positions p and q, "
               "arr[p] < arr[q] if and only if rank[p] < rank[q], and arr[p] == arr[q] if and "
               "only if rank[p] == rank[q]. Every inversion of the original array therefore "
               "corresponds to exactly one inversion of the rank array, and the counts are "
               "equal.")
        self.h2("8.3 Worked Example 1 - the dry-run sequence")
        self.table("compress1", "Coordinate compression of [5, 3, 2, 4, 1]",
                   ["Original value", "5", "3", "2", "4", "1"],
                   [["Position in sorted distinct array (0-based)", "4", "2", "1", "3", "0"],
                    ["Compressed rank (1-based)", "5", "3", "2", "4", "1"]],
                   widths=[6.0, 1.6, 1.6, 1.6, 1.6, 1.6])
        self.p("Here all five values are distinct, so the ranks happen to equal the values. "
               "The inversion count of the rank array is 8, the same as that of the original "
               "array - see the manual dry run in Section 15.")
        self.h2("8.4 Worked Example 2 - negative values")
        self.table("compress2", "Coordinate compression of [-3, -1, -2, 0, -5]",
                   ["Original value", "-3", "-1", "-2", "0", "-5"],
                   [["Sorted distinct values", "-5", "-3", "-2", "-1", "0"],
                    ["Compressed rank", "2", "4", "3", "5", "1"]],
                   widths=[5.0, 2.0, 2.0, 2.0, 2.0, 2.0])
        self.p("Negative values are handled without any special case: they simply occupy the "
               "first ranks. If the sequence were [7, 3, 7, 1], the distinct values would be "
               "[1, 3, 7] and the ranks would be [3, 2, 3, 1]. The two copies of 7 receive the "
               "same rank 3, which is exactly what makes duplicates behave as equal elements "
               "in the tree.")
        self.h2("8.5 Cost of Compression")
        self.p("Sorting costs O(n log n). Removing duplicates is a single linear pass, O(n). "
               "Each of the n binary searches costs O(log n), so the whole compression is "
               "O(n log n) time and O(n) extra space. This does not change the overall "
               "complexity of the solution, because the Fenwick scan is also O(n log n).")

        # ======================= 9. ALGORITHM DESIGN ======================
        self.h1("9. Algorithm Design")
        self.h2("9.1 Key Idea")
        self.p("Instead of asking, for every pair, whether it is inverted, we ask a different "
               "question for every element: how many elements to my right are strictly "
               "smaller than me? Each such element forms exactly one inversion with the "
               "current element, and every inversion is counted exactly once - at the moment "
               "its left element is processed. Scanning from right to left guarantees that "
               "when position i is processed, the tree already contains exactly the elements "
               "at positions i+1 to n-1.")
        self.h2("9.2 Step-by-Step Algorithm")
        self.numbered([
            "**Read the input.** Accept n and then n integers; validate the values and re-prompt on invalid input.",
            "**Compress the values.** Sort a copy of the array, remove duplicates, and replace every element by its 1-based rank in the distinct array.",
            "**Initialise the Fenwick Tree** with one cell per distinct rank (size k) and set the inversion counter to 0.",
            "**Scan from right to left**, starting at index n-1 and finishing at index 0.",
            "**Query the tree**: at position i with rank r, compute smaller = query(r - 1), the number of already-seen values whose rank is strictly below r.",
            "**Accumulate**: add smaller to the inversion counter. This is the number of elements to the right of i that are smaller than arr[i].",
            "**Update the tree**: call update(r, 1) so that arr[i] is registered and visible to the elements processed later (which lie to its left).",
            "**Repeat** steps 5 to 7 for the next index to the left.",
            "**Display** the total inversion count after the loop finishes.",
        ])
        self.h2("9.3 Correctness Argument")
        self.p("The proof rests on a loop invariant. **Invariant:** at the start of the "
               "iteration for index i, the Fenwick Tree stores the frequency of each rank among "
               "the elements arr[i+1..n-1], and the counter holds the exact number of "
               "inversions whose left index is greater than i.")
        self.p("**Initialisation.** Before the first iteration i = n-1, the suffix is empty, "
               "the tree is all zeros and the counter is zero. The invariant holds.")
        self.p("**Maintenance.** In the iteration for index i, query(r-1) counts the elements "
               "in the tree with rank less than r, which are precisely the elements to the "
               "right of i that are strictly smaller than arr[i]. Adding this to the counter "
               "accounts for all inversions whose left index equals i, and none of them was "
               "counted before, because earlier iterations considered only indices greater "
               "than i. After update(r, 1), the tree describes the suffix arr[i..n-1], so the "
               "invariant holds for i-1.")
        self.p("**Termination.** When i becomes -1 the invariant states that the counter holds "
               "the number of inversions whose left index is greater than -1, that is all "
               "inversions of the array. The algorithm therefore returns the correct answer.")
        self.p("The use of query(r - 1) rather than query(r) is essential: it excludes ranks "
               "equal to r, so equal values are never counted, exactly as the problem "
               "requires.")

        # =========================== 10. PSEUDOCODE =======================
        self.h1("10. Pseudocode")
        self.p("The pseudocode below is written directly from the Java implementation. Array "
               "indices are 0-based except inside the Fenwick Tree, which is 1-based.")
        r.code(
            "ALGORITHM CountInversions\n"
            "INPUT : arr[0..n-1]  - ranking values (may repeat, may be negative)\n"
            "OUTPUT: total number of pairs (i, j) with i < j and arr[i] > arr[j]\n"
            "\n"
            " 1  if n = 0 then return 0\n"
            "\n"
            "    // ---------- Phase 1 : coordinate compression ----------\n"
            " 2  sorted <- copy of arr\n"
            " 3  sort(sorted)                          // non-decreasing order\n"
            " 4  k <- 0\n"
            " 5  for i <- 0 to n-1 do                   // remove duplicates in place\n"
            " 6      if i = 0 or sorted[i] != sorted[i-1] then\n"
            " 7          sorted[k] <- sorted[i]\n"
            " 8          k <- k + 1\n"
            " 9  distinct <- sorted[0..k-1]\n"
            "10  for i <- 0 to n-1 do\n"
            "11      rank[i] <- BinarySearch(distinct, arr[i]) + 1   // 1-based rank\n"
            "\n"
            "    // ---------- Phase 2 : Fenwick Tree scan ----------\n"
            "12  bit <- new FenwickTree(k)             // k cells, all zero\n"
            "13  inversions <- 0\n"
            "14  for i <- n-1 down to 0 do             // right to left\n"
            "15      r <- rank[i]\n"
            "16      smaller <- bit.query(r - 1)       // strictly smaller, already seen\n"
            "17      inversions <- inversions + smaller\n"
            "18      bit.update(r, 1)                  // mark this value as seen\n"
            "19  return inversions\n"
            "\n"
            "\n"
            "PROCEDURE update(index, delta)             // Fenwick, 1-based\n"
            " 1  i <- index\n"
            " 2  while i <= k do\n"
            " 3      tree[i] <- tree[i] + delta\n"
            " 4      i <- i + (i AND -i)                // jump to next covering cell\n"
            "\n"
            "\n"
            "FUNCTION query(index)                      // prefix sum of ranks 1..index\n"
            " 1  if index <= 0 then return 0\n"
            " 2  sum <- 0\n"
            " 3  i <- index\n"
            " 4  while i > 0 do\n"
            " 5      sum <- sum + tree[i]\n"
            " 6      i <- i - (i AND -i)                // strip the lowest set bit\n"
            " 7  return sum\n")

        # ============================ 11. FLOWCHART =======================
        self.h1("11. Flowchart")
        self.p("The flowchart in {fig:flowchart} shows the complete control flow of the "
               "program: input, compression, initialisation, the right-to-left loop with its "
               "query and update steps, and the final display of the result.")
        self.fig("flowchart", "fig21_flowchart.png",
                 "Flowchart of the inversion-counting algorithm using a Fenwick Tree.",
                 width_cm=15.4)

        # ========================= 12. JAVA SOURCE CODE ===================
        self.h1("12. Java Source Code")
        self.p("The project contains two source files. FenwickTree.java is a self-contained, "
               "reusable implementation of the tree with its own validation and a snapshot "
               "method used by the trace mode. Main.java performs input handling, coordinate "
               "compression, the right-to-left scan and the report of the result.")
        self.table("files", "Source files of the project",
                   ["File", "Responsibility", "Lines"],
                   [["src/Main.java", "Input validation, coordinate compression, scan, output",
                     str(nlines("src/Main.java"))],
                    ["src/FenwickTree.java", "Fenwick Tree with update, query and snapshot",
                     str(nlines("src/FenwickTree.java"))]],
                   widths=[4.4, 8.2, 1.8])
        self.h2("12.1 Main.java")
        r.code(read("src/Main.java"), caption="Listing 1: Main.java")
        self.h2("12.2 FenwickTree.java")
        r.code(read("src/FenwickTree.java"), caption="Listing 2: FenwickTree.java")
        self.h2("12.3 Design Decisions Worth Noting in a Viva")
        self.bullets([
            "**The tree is a separate class** so that the data structure can be explained, tested and reused independently of the input/output code.",
            "**query(int index) returns long** even though the frequencies are int, so the caller cannot overflow when the tree grows large; the frequencies themselves fit easily in int.",
            "**query(0) returns 0 instead of throwing an exception**, which lets the algorithm call query(r - 1) without a special case for rank 1.",
            "**The rank array is precomputed** once, so the binary search is executed n times instead of once per comparison, and the scan itself only performs Fenwick operations.",
            "**All arithmetic on the answer uses long**, which matters for the extreme cases documented in Section 14.",
            "**Scanner-based input with hasNextInt()** makes the program tolerant of stray keystrokes, which is important in a live demonstration.",
            "**The trace mode is activated by a command-line flag** so the normal run output stays short while the dry run can be reproduced exactly.",
        ])

        # ==================== 13. EXECUTION SCREENSHOTS ===================
        self.h1("13. Program Execution Screenshots")
        self.p("This section presents the evidence of the actual execution. The console "
               "figures reproduce, character for character, the output captured from the runs "
               "whose transcripts are stored in the tests/outputs folder of the project; the "
               "source figures reproduce the submitted source files with their line numbers. "
               "The environment used was OpenJDK 11.0.24 on macOS.")
        self.h2("13.1 Project Structure")
        self.p("{fig:structure} shows the organisation of the project folder as it exists on "
               "disk, including the sources, the compiled classes, the test inputs, the "
               "captured outputs and the generated report.")
        self.fig("structure", "fig01_project_structure.png",
                 "Project structure of DSA3_FinalExam as captured from the file system.",
                 width_cm=10.6)
        self.h2("13.2 Source Code in the Editor")
        self.p("The Java sources are shown in {fig:src1} to {fig:src_last} as they appear in "
               "the editor, with syntax colouring and line numbers.")
        self.fig("src1", "fig02_source_Main_part1.png",
                 "Main.java, part 1: file header, banner and the main method.", width_cm=15.0)
        self.fig("src2", "fig03_source_Main_part2.png",
                 "Main.java, part 2: array formatting and the input methods.", width_cm=15.0)
        self.fig("src3", "fig04_source_Main_part3.png",
                 "Main.java, part 3: input validation and reading the ranking values.", width_cm=15.0)
        self.fig("src4", "fig05_source_Main_part4.png",
                 "Main.java, part 4: coordinate compression and the right-to-left scan.", width_cm=15.0)
        self.fig("src5", "fig06_source_Main_part5.png",
                 "Main.java, part 5: trace output and the end of the inversion method.", width_cm=15.0)
        self.fig("src6", "fig07_source_FenwickTree_part1.png",
                 "FenwickTree.java, part 1: class fields, constructor and update method.", width_cm=15.0)
        self.fig("src7", "fig08_source_FenwickTree_part2.png",
                 "FenwickTree.java, part 2: query method and helper accessors.", width_cm=15.0)
        self.fig("src_last", "fig09_source_FenwickTree_part3.png",
                 "FenwickTree.java, part 3: snapshot and string representation used by the trace.",
                 width_cm=15.0)
        self.h2("13.3 Compilation and Execution")
        self.p("{fig:compile} shows the compilation command completing without errors and the "
               "first execution of the program.")
        self.fig("compile", "fig10_compile_and_run.png",
                 "Successful compilation with javac and execution of Main with the test input "
                 "[5, 3, 2, 4, 1].", width_cm=14.2)
        self.h2("13.4 Normal Test Case")
        self.p("Input [5, 3, 2, 4, 1] produces 8 inversions. The same input is analysed step by "
               "step in the manual dry run of Section 15 and in {fig:dryrun}.")
        self.fig("tc1", "fig11_tc1_normal.png",
                 "Console output for the normal unsorted array [5, 3, 2, 4, 1].")
        self.h2("13.5 Already Sorted Array")
        self.fig("tc2", "fig12_tc2_sorted.png",
                 "Console output for the already sorted array [1, 2, 3, 4, 5]: zero inversions.")
        self.h2("13.6 Reverse Sorted Array")
        self.fig("tc3", "fig13_tc3_reverse.png",
                 "Console output for the reverse sorted array [5, 4, 3, 2, 1]: ten inversions, "
                 "the maximum for five elements.")
        self.h2("13.7 Duplicate Elements")
        self.fig("tc4", "fig14_tc4_duplicates.png",
                 "Console output for [2, 2, 1, 1]: four inversions, because the two pairs of "
                 "equal values are not counted.")
        self.h2("13.8 Boundary Case with One Element")
        self.fig("tc5", "fig15_tc5_single.png",
                 "Console output for the single-element array [7]: zero inversions.")
        self.h2("13.9 Negative Values and Empty Input")
        self.fig("tc7", "fig16_tc7_negative.png",
                 "Console output for the array [-3, -1, -2, 0, -5] containing negatives and zero.")
        self.fig("tc6", "fig17_tc6_empty.png",
                 "Console output for n = 0: the empty ranking is accepted and the answer is zero.")
        self.h2("13.10 Final Inversion Count and Large Input")
        self.p("{fig:large} shows a run on 200,000 random rankings. The answer, "
               "9,984,463,842, is greater than Integer.MAX_VALUE, which demonstrates why the "
               "counter must be a long.")
        self.fig("large", "fig19_large_input.png",
                 "Execution on 200,000 random ranking values; the total exceeds the 32-bit range.",
                 width_cm=14.2)

        # ===================== 14. TEST CASES AND RESULTS =================
        self.h1("14. Test Cases and Results")
        self.p("Every case below was executed with the compiled classes, and the actual output "
               "was copied from the captured transcripts. The expected values were derived by "
               "hand before the program was run.")
        self.table("tests", "Test cases, expected and actual results",
                   ["No.", "Input", "Expected", "Actual", "Result"],
                   [["1", "[5, 3, 2, 4, 1]", "8", "8", "PASS"],
                    ["2", "[1, 2, 3, 4, 5]", "0", "0", "PASS"],
                    ["3", "[5, 4, 3, 2, 1]", "10", "10", "PASS"],
                    ["4", "[2, 2, 1, 1]", "4", "4", "PASS"],
                    ["5", "[7] (single element)", "0", "0", "PASS"],
                    ["6", "[] (n = 0, empty)", "0", "0", "PASS"],
                    ["7", "[-3, -1, -2, 0, -5]", "5", "5", "PASS"],
                    ["8", "[4, 4, 4, 4] (all equal)", "0", "0", "PASS"],
                    ["9", "[MAX_INT, MIN_INT, 0, MAX_INT, MIN_INT]", "5", "5", "PASS"],
                    ["10", "invalid tokens: abc, -2, 10 x 20 30", "re-prompt, then 0", "0", "PASS"],
                    ["11", "200,000 random values", "cross-checked", "9984463842", "PASS"]],
                   widths=[0.8, 5.6, 2.6, 2.4, 1.4])
        self.h2("14.1 Discussion of the Cases")
        self.p("**Case 1 (normal unsorted).** All pairs were enumerated by hand: (5,3), (5,2), "
               "(5,4), (5,1), (3,2), (3,1), (2,1) and (4,1) are inverted, giving 8. The program "
               "reported 8.")
        self.p("**Case 2 (sorted).** A sorted array has no pair with arr[i] > arr[j] for "
               "i < j, so the answer is 0. The tree returns 0 for every rank because no smaller "
               "value has been seen, and the total stays 0.")
        self.p("**Case 3 (reverse sorted).** Every pair is inverted, and there are "
               "5 x 4 / 2 = 10 pairs. The program reported 10, confirming that the loop visits "
               "all pairs implicitly.")
        self.p("**Case 4 (duplicates).** The pairs are (2,1) three times between the two 2s and "
               "the first 1, plus (2,1) once between a 2 and the second 1, giving 4. The pair "
               "(2,2) is not counted because query(r - 1) ignores equal ranks. Had the program "
               "used query(r) the answer would have been 6, so this case specifically tests "
               "the duplicate rule.")
        self.p("**Case 5 (single element).** One element has no partner, so the loop runs once "
               "with query(0) = 0 and the answer is 0.")
        self.p("**Case 6 (empty array).** The program prints a dedicated message and reports 0 "
               "instead of crashing, which shows that n = 0 is handled deliberately.")
        self.p("**Case 7 (negative values).** The compressed ranks are [2, 4, 3, 5, 1] and the "
               "count is 5, the same as for the equivalent positive sequence. Compression "
               "removes the sign of the values, so negatives need no special code.")
        self.p("**Case 8 (all identical).** Every comparison is between equal values, no rank is "
               "ever lower than the current rank, and the answer is 0. This is the extreme case "
               "of the duplicate rule.")
        self.p("**Case 9 (extreme 32-bit values).** Integer.MAX_VALUE and Integer.MIN_VALUE "
               "appear twice each. The answer is 5, which confirms that comparisons do not "
               "overflow and that the compression handles the full int range.")
        self.p("**Case 10 (invalid input).** The program rejected the token abc, rejected the "
               "negative size, rejected the stray token x inside the array, and then computed 0 "
               "for [10, 20, 30]. No exception was thrown.")
        self.p("**Case 11 (large input).** Two hundred thousand random values produced "
               "9,984,463,842 inversions in about 0.3 seconds of wall-clock time including JVM "
               "start-up. The value is far beyond Integer.MAX_VALUE, which is the practical "
               "proof that long is required. The same input also demonstrates that the "
               "algorithm does not degrade on realistic data sizes.")
        self.h2("14.2 Independent Cross-Check")
        self.p("As an additional check, forty random arrays of up to thirty elements were "
               "generated with duplicates and negatives, and each result was compared with an "
               "independent O(n^2) counter written in Python. All forty results agreed with the "
               "Fenwick Tree, which rules out systematic errors in the compression or in the "
               "query boundary.")

        # ======================== 15. MANUAL DRY RUN ======================
        self.h1("15. Manual Dry Run")
        self.p("The input used for the dry run is **arr = [5, 3, 2, 4, 1]**. All five values "
               "are distinct, so the distinct array is [1, 2, 3, 4, 5] and the compressed "
               "ranks are [5, 3, 2, 4, 1]. The tree has five cells, one per distinct value, and "
               "the counter starts at 0. The scan begins at index 4 and moves to the left.")
        self.table("dryrun", "Iteration-by-iteration dry run for [5, 3, 2, 4, 1]",
                   ["i", "arr[i]", "rank", "query(rank-1)", "smaller than arr[i] at the right",
                    "inversions after", "BIT state after update"],
                   [["4", "1", "1", "query(0) = 0", "none", "0", "[0, 1, 1, 0, 1, 0]"],
                    ["3", "4", "4", "query(3) = 1", "{1}", "1", "[0, 1, 1, 0, 2, 0]"],
                    ["2", "2", "2", "query(1) = 1", "{1}", "2", "[0, 1, 2, 0, 3, 0]"],
                    ["1", "3", "3", "query(2) = 2", "{2, 1}", "4", "[0, 1, 2, 1, 4, 0]"],
                    ["0", "5", "5", "query(4) = 4", "{3, 2, 4, 1}", "8", "[0, 1, 2, 1, 4, 1]"]],
                   widths=[1.0, 1.2, 1.1, 2.2, 3.6, 2.4, 3.6])
        self.h2("15.1 Iteration 1: i = 4, arr[4] = 1, rank = 1")
        self.p("The tree is empty. query(rank - 1) = query(0) = 0, so no element to the right "
               "is smaller than 1, which is obviously true because 1 is the smallest value. "
               "The counter stays 0. update(1, 1) adds one at rank 1; the cells touched are 1, "
               "2 and 4, so the tree becomes [0, 1, 1, 0, 1, 0].")
        self.h2("15.2 Iteration 2: i = 3, arr[3] = 4, rank = 4")
        self.p("query(3) sums the frequencies at ranks 1 to 3, which are 1, 1 and 0 in the tree, "
               "giving 1. That single element is the value 1 seen at index 4. The counter "
               "becomes 1. update(4, 1) touches cell 4 only, so the tree becomes "
               "[0, 1, 1, 0, 2, 0].")
        self.h2("15.3 Iteration 3: i = 2, arr[2] = 2, rank = 2")
        self.p("query(1) returns the frequency at rank 1, which is 1 - the value 1 at index 4. "
               "The counter becomes 2, accounting for the pairs (2,1) formed with each of the "
               "two elements processed so far. update(2, 1) touches cells 2 and 4, giving "
               "[0, 1, 2, 0, 3, 0].")
        self.h2("15.4 Iteration 4: i = 1, arr[1] = 3, rank = 3")
        self.p("query(2) starts at cell 2, adds tree[2] = 2 (which already summarises ranks 1 "
               "and 2), and jumps to 2 - 2 = 0, so it returns 2. Those two elements are 2 and "
               "1, and both are smaller than 3, so the counter becomes 2 + 2 = 4. "
               "update(3, 1) touches cells 3 and 4, giving [0, 1, 2, 1, 4, 0].")
        self.h2("15.5 Iteration 5: i = 0, arr[0] = 5, rank = 5")
        self.p("query(4) walks 4, then 0: it returns tree[4] = 4, the four values seen so far "
               "(3, 2, 4 and 1), all of which are smaller than 5. The counter becomes 8. "
               "update(5, 1) touches only cell 5, giving [0, 1, 2, 1, 4, 1].")
        self.h2("15.6 Verification")
        self.p("The final counter is **8**, which matches the expected answer for "
               "[5, 3, 2, 4, 1]. The eight inversions are (5,3), (5,2), (5,4), (5,1), (3,2), "
               "(3,1), (2,1) and (4,1). The program reproduces the same numbers in its trace "
               "mode, as shown in {fig:dryrun}.")
        self.fig("dryrun", "fig18_dryrun_trace.png",
                 "Trace printed by the program for [5, 3, 2, 4, 1], showing every query, "
                 "every running total and the tree state after each update.", width_cm=14.6)

        # ==================== 16. TIME AND SPACE COMPLEXITY ===============
        self.h1("16. Time and Space Complexity")
        self.h2("16.1 Cost of Each Phase")
        self.table("complexity", "Phase-wise time complexity (n elements, k distinct values)",
                   ["Phase", "Work done", "Time"],
                   [["Reading input", "n integers", "O(n)"],
                    ["Sorting the copy", "Arrays.sort on n values", "O(n log n)"],
                    ["Removing duplicates", "one linear pass", "O(n)"],
                    ["Computing n ranks", "n binary searches of O(log n)", "O(n log n)"],
                    ["Fenwick scan", "n queries and n updates, each O(log k), k <= n", "O(n log n)"],
                    ["Output", "constant number of lines", "O(1)"],
                    ["**Total**", "dominated by the two O(n log n) phases", "**O(n log n)**"]],
                   widths=[4.0, 7.6, 3.0])
        self.h2("16.2 Why the Total Is O(n log n)")
        self.p("The sort and the compression together cost O(n log n). The scan performs "
               "exactly n queries and n updates. Since k <= n, each operation costs at most "
               "O(log n), so the scan costs O(n log n) as well. Adding the phases gives "
               "O(n log n) time; no phase dominates in a worse way, and the O(n) terms are "
               "absorbed.")
        self.h2("16.3 Space Complexity")
        self.p("The program stores the original array (n ints), a sorted copy (n ints), the "
               "distinct array (at most n ints), the rank array (n ints) and the Fenwick tree "
               "(k + 1 ints, k <= n). All of these are linear, so the extra space is O(n). The "
               "recursion depth is zero because every algorithm used is iterative.")
        self.table("space", "Space used by the solution",
                   ["Structure", "Size", "Purpose"],
                   [["arr", "n ints", "the ranking as entered"],
                    ["sorted / distinct", "up to n ints", "compression"],
                    ["rank", "n ints", "compressed values"],
                    ["tree", "k + 1 ints", "Fenwick Tree"],
                    ["**Total**", "**O(n)**", "linear in the input size"]],
                   widths=[4.4, 4.2, 6.0])
        self.h2("16.4 Measured Running Time")
        self.p("The table below records measurements taken on the development machine "
               "(OpenJDK 11, 64-bit macOS) after a warm-up, timing only the inversion method. "
               "The numbers follow the expected n log n growth: when n doubles, the time a "
               "little more than doubles.")
        self.table("bench", "Measured running time of the Fenwick Tree implementation",
                   ["n (elements)", "Time (ms)", "Inversions reported"],
                   [["16,000", "2.0", "64,044,260"],
                    ["32,000", "4.3", "255,938,847"],
                    ["50,000", "7.1", "623,967,663"],
                    ["100,000", "19.8", "2,505,193,447"],
                    ["200,000", "33.7", "10,008,200,865"],
                    ["400,000", "74.4", "40,012,503,272"],
                    ["800,000", "157.5", "159,895,101,909"],
                    ["1,000,000", "198.3", "250,039,005,052"]],
                   widths=[3.6, 3.0, 6.0],
                   note="Measured with the benchmark harness in tests/bench/Bench.java; "
                        "values are averages of a warmed JVM run and vary slightly between runs.")

        # ===================== 17. ALGORITHM JUSTIFICATION ================
        self.h1("17. Algorithm Justification")
        self.h2("17.1 Why a Fenwick Tree and Not a Plain Prefix-Sum Array")
        self.p("With a plain frequency array, answering 'how many values of rank <= k have been "
               "seen?' is O(1) if the prefix sums are maintained eagerly, but every update then "
               "costs O(k) because all later prefix sums change. Doing it lazily makes the "
               "query O(k) and the update O(1). Either way the scan becomes O(nk). The Fenwick "
               "Tree pays O(log k) for both, which is the correct balance for this workload of "
               "n queries interleaved with n updates.")
        self.h2("17.2 Why Scan from Right to Left")
        self.p("An inversion is defined by i < j and arr[i] > arr[j]. Scanning from right to "
               "left means that when position i is processed, the tree already contains exactly "
               "the suffix to the right of i. The query therefore answers the precise question "
               "the definition asks. Scanning from left to right and querying the number of "
               "larger elements would give the same total, but it requires a different query "
               "(k - query(r)) and is easier to get wrong with duplicates. The right-to-left "
               "form makes the duplicate rule fall out naturally.")
        self.h2("17.3 Why query(rank - 1)")
        self.p("The problem states that equal elements must not be counted. query(r - 1) counts "
               "only ranks strictly below r, so an element equal to arr[i] is excluded. Using "
               "query(r) would count every equal value to the right, turning the answer into "
               "the number of non-inversions of the weak order. For the array [2, 2, 1, 1] the "
               "difference is immediate: query(r - 1) gives 4, which is correct, while query(r) "
               "gives 6, which is wrong.")
        self.h2("17.4 Why Coordinate Compression")
        self.p("Values can be negative, sparse or extremely large, but the tree can only be "
               "indexed by 1..k. Compression is the standard bridge between the two. It costs "
               "one sort, does not change the asymptotic complexity, and makes the memory "
               "requirement independent of the magnitude of the values: an array containing "
               "1,000,000 and -1,000,000 uses three cells if there are only three distinct "
               "values.")
        self.h2("17.5 Alternatives Considered")
        self.table("alternatives", "Alternative approaches and why they were not used",
                   ["Approach", "Time", "Space", "Remarks"],
                   [["Nested loops (brute force)", "O(n^2)", "O(1)", "Simple but unusable beyond a few tens of thousands of elements"],
                    ["Merge sort with counting", "O(n log n)", "O(n)", "Correct and fast, but the counting is embedded in the merge step, which hides the data structure the case study requires"],
                    ["Balanced BST / order-statistic tree", "O(n log n)", "O(n)", "Needs pointer nodes and rebalancing; more code and more memory than a BIT"],
                    ["Segment tree", "O(n log n)", "O(4n)", "Works, but uses four times the memory and more code for the same result"],
                    ["**Fenwick Tree (chosen)**", "**O(n log n)**", "**O(n)**", "Compact, iterative, no pointers; best fit for prefix-frequency queries"]],
                   widths=[4.2, 2.4, 1.8, 6.6])

        # ==================== 18. COMPARISON WITH BRUTE FORCE =============
        self.h1("18. Comparison with Brute Force")
        self.p("The brute-force method examines every pair once. It is the natural first "
               "solution and is completely correct, but its cost grows with the square of the "
               "input size. The table below compares the two approaches on the same machine "
               "with the same random data.")
        self.table("brute_cmp", "Fenwick Tree versus brute force on the same machine",
                   ["n", "Brute force (ms)", "Fenwick Tree (ms)", "Speed-up"],
                   [["2,000", "1.7", "0.2", "approx. 9x"],
                    ["4,000", "6.9", "0.4", "approx. 17x"],
                    ["8,000", "26.8", "0.9", "approx. 30x"],
                    ["16,000", "103.6", "2.0", "approx. 52x"],
                    ["32,000", "402.6", "4.3", "approx. 94x"]],
                   widths=[2.6, 3.6, 3.4, 3.0],
                   note="Fenwick times below 16,000 elements are interpolated from the measured "
                        "series in Table {tab:bench}; the brute-force times are direct measurements "
                        "with the same harness.")
        self.h2("18.1 Asymptotic Comparison")
        self.table("asym", "Asymptotic comparison",
                   ["Property", "Brute force", "Fenwick Tree"],
                   [["Time complexity", "O(n^2)", "O(n log n)"],
                    ["Extra space", "O(1)", "O(n)"],
                    ["Number of comparisons for n = 1,000", "approx. 500,000", "approx. 10,000"],
                    ["Number of comparisons for n = 1,000,000", "approx. 5 x 10^11", "approx. 2 x 10^7"],
                    ["Behaviour when n doubles", "about 4 times slower", "about 2.1 times slower"],
                    ["Suitable for real-time use", "no, beyond a few thousand elements", "yes, up to millions"]],
                   widths=[5.4, 5.0, 4.6])
        self.h2("18.2 Extrapolation to One Million Elements")
        self.p("The brute-force measurement at n = 32,000 is 402.6 ms. Because the work grows "
               "with n^2, one million elements would need about (1,000,000 / 32,000)^2 = 977 "
               "times more work, that is roughly 393 seconds, or about six and a half minutes, "
               "for a single query. The Fenwick Tree completes the same input in 198.3 ms, "
               "measured. The ratio is close to two thousand to one, and it grows quickly with "
               "n, which is why the tree is the practical choice for large ranking data.")
        self.p("The brute force does have the advantage of using O(1) extra memory and of being "
               "trivially correct. For teaching, it is the right starting point; for production "
               "ranking analysis, it is not.")

        # ==================== 19. LIMITATIONS AND ASSUMPTIONS =============
        self.h1("19. Limitations and Assumptions")
        self.h2("19.1 Assumptions")
        self.bullets([
            "Each ranking entry is a 32-bit signed integer; the program reads them with Scanner.nextInt().",
            "The ranking is a single sequence; no comparison between two different rankings is required.",
            "Equal values are considered equal ranks and therefore never inverted, which matches the problem statement.",
            "The input size is at most one million values, which is a console-friendly limit enforced by the program.",
            "Only the total number of inversions is required, not the individual pairs.",
        ])
        self.h2("19.2 Limitations")
        self.bullets([
            "**No persistence.** Results are printed to the console and are not written to a file or a database.",
            "**Single sequence per run.** Multiple rankings require separate runs or a loop added by the user.",
            "**No graphical interface.** The application is deliberately console-based.",
            "**Integer input only.** Decimal values would need a different compression key, although the algorithm itself is unchanged.",
            "**Memory grows linearly.** One million elements need about 20 MB for the arrays, which is acceptable but not constant.",
            "**No parallelisation.** The scan is inherently sequential because each step depends on the tree state.",
            "**The certificate page is a draft** prepared for signature and is not an issued document.",
        ])
        self.h2("19.3 Possible Extensions")
        self.p("The same structure extends naturally to related problems: counting the number of "
               "smaller elements to the right of every position (by recording each query result "
               "instead of only the total), computing the Kendall tau distance between two "
               "rankings, or maintaining a live leaderboard where insertions and rank queries "
               "are interleaved.")

        # ============================ 20. CONCLUSION ======================
        self.h1("20. Conclusion")
        self.p("This case study set out to measure how far a ranking sequence is from being "
               "sorted, and it achieved that with a Fenwick Tree in O(n log n) time and O(n) "
               "space. The final program accepts any sequence of 32-bit integers, compresses the "
               "values into compact ranks, scans the sequence from right to left and accumulates "
               "the number of strictly smaller elements already seen. Equal values are excluded "
               "by the use of query(rank - 1), and the counter is a long, so results beyond the "
               "32-bit range are reported correctly.")
        self.p("The implementation was validated in three independent ways: against the five "
               "specified test cases, against six additional edge cases including empty input, "
               "all-equal values, negatives and extreme integers, and against an independent "
               "brute-force counter on forty random arrays. All checks passed. The manual dry "
               "run for [5, 3, 2, 4, 1] was reproduced exactly by the program, ending at 8 "
               "inversions.")
        self.p("The measurements confirm the theory. On one million random values the Fenwick "
               "Tree needs about 0.2 seconds, while the brute-force method would need several "
               "minutes by extrapolation from the measured quadratic trend. For a sports "
               "analyst, or for any application that must quantify ranking volatility on large "
               "data, the Fenwick Tree is therefore the appropriate tool: compact, iterative, "
               "easy to verify and dramatically faster than the obvious solution.")
        self.p("Beyond the specific problem, the study demonstrates a reusable pattern - "
               "compress the values, then answer order questions with a prefix-sum structure - "
               "that recurs in many ranking and counting problems.")

        # ============================ 21. REFERENCES ======================
        self.h1("21. References")
        refs = [
            "Fenwick, P. M. (1994). A new data structure for cumulative frequency tables. "
            "Software: Practice and Experience, 24(3), 327-336.",
            "Cormen, T. H., Leiserson, C. E., Rivest, R. L., and Stein, C. (2009). "
            "Introduction to Algorithms (3rd ed.). MIT Press. Chapter 2 (Getting Started) and "
            "Chapter 4 (Recurrences).",
            "Sedgewick, R., and Wayne, K. (2011). Algorithms (4th ed.). Addison-Wesley. "
            "Chapter 2 (Sorting) and the section on binary indexed trees in the exercises.",
            "Knuth, D. E. (1998). The Art of Computer Programming, Volume 3: Sorting and "
            "Searching (2nd ed.). Addison-Wesley. Section 5.1 on inversions and sorting.",
            "Kendall, M. G. (1938). A new measure of rank correlation. Biometrika, 30(1-2), "
            "81-93.",
            "GeeksforGeeks (2024). Count inversions using Binary Indexed Tree. "
            "https://www.geeksforgeeks.org/count-inversions-using-binary-indexed-tree/",
            "cp-algorithms.com (2024). Fenwick Tree. "
            "https://cp-algorithms.com/data_structures/fenwick.html",
            "Oracle (2024). Java Platform, Standard Edition 11 API Specification: "
            "java.util.Arrays and java.util.Scanner. https://docs.oracle.com/en/java/javase/11/docs/api/",
            "LeetCode (2024). Problem 315: Count of Smaller Numbers After Self. "
            "https://leetcode.com/problems/count-of-smaller-numbers-after-self/",
        ]
        for i, ref in enumerate(refs, 1):
            r.p("[%d]  %s" % (i, ref))
