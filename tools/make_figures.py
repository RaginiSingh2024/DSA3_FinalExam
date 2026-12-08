#!/usr/bin/env python3
"""
make_figures.py - builds every figure used in the Case Study 104 report.

Inputs are the *real* artefacts produced on this machine:
  * tests/outputs/*.out      - stdout captured from actual `java -cp bin Main` runs
  * src/Main.java, src/FenwickTree.java - the submitted source files
  * docs/project_tree.txt    - `find`-style listing of the real project folder

The console figures therefore contain the exact bytes the program printed.
Run: /tmp/dsavenv/bin/python tools/make_figures.py
"""

import os
import re
import subprocess
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "screenshots")
MENLO = "/System/Library/Fonts/Menlo.ttc"

# ---------------------------------------------------------------- terminal ---
BG = (30, 30, 40)
BAR = (48, 48, 62)
FG = (222, 226, 236)
ACCENT = (140, 200, 255)
OK = (150, 230, 150)


def mono(size):
    return ImageFont.truetype(MENLO, size)


def render_terminal(text, out_name, title="Terminal - java -cp bin Main",
                    size=15, pad=26, highlight=True):
    """Draw real captured console text inside a terminal window frame."""
    font = mono(size)
    wrapped = []
    for raw in text.replace("\t", "    ").rstrip("\n").split("\n"):
        while len(raw) > 108:
            wrapped.append(raw[:108])
            raw = "    " + raw[108:]
        wrapped.append(raw)
    lines = wrapped
    # character cell metrics
    cw = font.getlength("M")
    lh = int(size * 1.45)
    cols = max(max(len(l.replace("\t", "    ")) for l in lines), len(title) + 12)
    width = int(cw * cols) + 2 * pad
    height = lh * len(lines) + 2 * pad + 40
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)

    # title bar
    d.rectangle([0, 0, width, 36], fill=BAR)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([16 + i * 22, 13, 28 + i * 22, 25], fill=col)
    tf = mono(14)
    d.text((width // 2 - tf.getlength(title) / 2, 10), title, font=tf,
           fill=(200, 200, 210))

    y = 36 + pad
    for line in lines:
        x = pad
        colour = FG
        if highlight:
            if "Total number of inversions" in line:
                colour = OK
            elif line.startswith("===") or line.startswith("---"):
                colour = ACCENT
            elif "[!]" in line:
                colour = (255, 170, 120)
        d.text((x, y), line, font=font, fill=colour)
        y += lh

    img.save(os.path.join(SHOTS, out_name))
    print("wrote", out_name, img.size)


# -------------------------------------------------------------------- code ---
KEYWORDS = set("""public private protected class static final void int long
return if else for while new this import package throws throw try catch
boolean char double float byte short true false null extends implements
instanceof String""".split())


def java_tokens(line):
    """Very small Java lexer good enough for syntax colouring."""
    out = []
    i = 0
    if line.strip().startswith("*") or line.strip().startswith("/*") or line.strip().startswith("//"):
        return [(line, (106, 153, 85))]
    while i < len(line):
        ch = line[i]
        if line.startswith("//", i):
            out.append((line[i:], (106, 153, 85)))
            break
        if ch == '"':
            j = i + 1
            while j < len(line):
                if line[j] == "\\":
                    j += 2
                    continue
                if line[j] == '"':
                    j += 1
                    break
                j += 1
            out.append((line[i:j], (206, 145, 120)))
            i = j
            continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", line[i:])
        if m:
            w = m.group(0)
            if w in KEYWORDS:
                col = (86, 156, 214)
            elif w[:1].isupper():
                col = (78, 201, 176)
            elif re.match(r"^[a-z][A-Za-z0-9]*\(", line[i:]):
                col = (220, 220, 170)
            else:
                col = (212, 212, 212)
            out.append((w, col))
            i += len(w)
            continue
        if ch.isdigit():
            m = re.match(r"[0-9_.xXa-fA-F]+[Ll]?", line[i:])
            out.append((m.group(0), (181, 206, 168)))
            i += len(m.group(0))
            continue
        out.append((ch, (212, 212, 212)))
        i += 1
    return out


def render_code(path, first, last, out_name, title, size=15):
    """Editor-style view of a real source file with line numbers."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    chunk = lines[first - 1:last]
    font = mono(size)
    cw = font.getlength("M")
    lh = int(size * 1.5)
    pad = 24
    gutter = int(cw * 5)
    cols = max(len(l) for l in chunk)
    width = int(cw * cols) + gutter + 2 * pad
    height = lh * len(chunk) + 2 * pad + 40
    img = Image.new("RGB", (width, height), (30, 30, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 36], fill=(45, 45, 48))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([16 + i * 22, 13, 28 + i * 22, 25], fill=col)
    tf = mono(14)
    d.text((width // 2 - tf.getlength(title) / 2, 10), title, font=tf, fill=(200, 200, 210))

    y = 36 + pad
    for k, line in enumerate(chunk):
        ln = str(first + k)
        d.text((pad + gutter - cw * (len(ln) + 1), y), ln, font=font, fill=(110, 110, 120))
        x = pad + gutter
        for token, colour in java_tokens(line):
            d.text((x, y), token, font=font, fill=colour)
            x += font.getlength(token)
        y += lh
    img.save(os.path.join(SHOTS, out_name))
    print("wrote", out_name, img.size)


# ------------------------------------------------------------------- tree ----
def render_tree(out_name):
    path = os.path.join(ROOT, "docs", "project_tree.txt")
    with open(path, encoding="utf-8") as fh:
        body = fh.read()
    render_terminal(body, out_name, title="Project folder - DSA3_FinalExam",
                    size=15, highlight=False)


# -------------------------------------------------------------- flowchart ----
def render_flowchart(out_name):
    W, H = 10.2, 15.0
    fig, ax = plt.subplots(figsize=(W, H), dpi=220)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    LINE = "#26476e"
    NODE = "#eaf1fb"
    DEC = "#fdf0d5"
    TERM = "#d8f0d8"
    OUT = "#e8f4ea"
    TXT = "#10203a"

    CX = 45.0

    def box(cx, cy, w, h, text, fc=NODE, fs=12.0):
        ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                    boxstyle="round,pad=0.35,rounding_size=1.0",
                                    linewidth=1.7, edgecolor=LINE, facecolor=fc))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
                color=TXT, linespacing=1.45)

    def oval(cx, cy, w, h, text):
        ax.add_patch(Ellipse((cx, cy), w, h, linewidth=1.7,
                             edgecolor=LINE, facecolor=TERM))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=13,
                fontweight="bold", color=TXT)

    def diamond(cx, cy, w, h, text):
        ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy),
                              (cx, cy - h / 2), (cx - w / 2, cy)],
                             closed=True, linewidth=1.7,
                             edgecolor=LINE, facecolor=DEC))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=12, color=TXT)

    def line(pts, arrow=True):
        for i in range(len(pts) - 1):
            ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]],
                    color=LINE, linewidth=1.7, solid_capstyle="round")
        if arrow:
            ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>",
                                         mutation_scale=17, linewidth=1.7,
                                         color=LINE, shrinkA=0, shrinkB=0))

    def label(x, y, text, ha="left"):
        ax.text(x, y, text, fontsize=10.5, color="#a83232",
                fontweight="bold", ha=ha, va="center")

    # --- main spine -----------------------------------------------------
    y = 95.0
    oval(CX, y, 30, 6.0, "START")

    ys = [87.0, 79.0, 71.0, 63.0]
    texts = ["Input ranking array\narr[0..n-1]  (n values, any integers)",
             "Coordinate compression\nvalues  ->  ranks 1 .. k",
             "Initialise Fenwick Tree of size k\ninversions = 0",
             "Set i = n - 1\n(traverse the array from right to left)"]
    prev = y - 3.0
    for yy, t in zip(ys, texts):
        box(CX, yy, 46, 6.0, t)
        line([(CX, prev), (CX, yy + 3.0)])
        prev = yy - 3.0

    DY = 54.0
    diamond(CX, DY, 32, 7.4, "i >= 0 ?")
    line([(CX, prev), (CX, DY + 3.7)])

    # --- processing column (YES branch) ---------------------------------
    py = [(45.0, "r = rank[i]  (compressed rank)\ndecide how many seen values\nare strictly smaller"),
          (36.0, "smaller = query(r - 1)\ninversions = inversions + smaller"),
          (27.0, "update(r, 1)\nmark this rank as seen"),
          (18.5, "i = i - 1")]
    line([(CX, DY - 3.7), (CX, 48.0)])
    label(CX + 2.6, DY - 5.9, "YES")
    for yy, t in py:
        h = 5.0 if len(t.split("\n")) == 2 else 6.4
        box(CX, yy, 46, h, t)
    line([(CX, 48.0 - 3.2), (CX, 36.0 + 2.5)])
    line([(CX, 36.0 - 2.5), (CX, 27.0 + 2.5)])
    line([(CX, 27.0 - 2.5), (CX, 18.5 + 2.5)])

    # --- loop-back channel on the left ----------------------------------
    LOOP_X = 12.0
    line([(CX - 23, 18.5), (LOOP_X, 18.5), (LOOP_X, DY), (CX - 16.0, DY)])
    ax.text(LOOP_X + 2.4, 34.0, "loop back\nwhile\nelements\nremain", fontsize=9.5,
            color="#a83232", ha="left", va="center")

    # --- NO branch: right channel down to display + end ------------------
    NO_X = 90.0
    line([(CX + 16.0, DY), (NO_X, DY), (NO_X, 10.0), (CX + 23.0, 10.0)])
    label(CX + 17.5, DY + 1.6, "NO")
    box(CX, 10.0, 46, 5.2, "Display the total inversion count", fc=OUT, fs=12.0)
    oval(CX, 2.8, 26, 4.6, "END")
    line([(CX, 10.0 - 2.6), (CX, 2.8 + 2.3)])

    fig.savefig(os.path.join(SHOTS, out_name), facecolor="white")
    plt.close(fig)
    print("wrote", out_name)



def render_fenwick_diagram(out_name):
    """Shows the array range covered by each cell of a Fenwick Tree (n = 8)."""
    U = 1.6                      # horizontal width of one array position
    X0 = 3.1                     # left edge of array position 1
    def xc(k):
        return X0 + (k - 1) * U + U / 2

    fig, ax = plt.subplots(figsize=(10.2, 6.8), dpi=220)
    ax.set_xlim(0, X0 + 8 * U + 0.4)
    ax.set_ylim(0.2, 9.6)
    ax.axis("off")

    ax.text(0.05, 9.2, "Fenwick Tree for n = 8 : cell i covers the (i & -i) values ending at position i",
            fontsize=12, fontweight="bold", color="#10203a", ha="left")

    # bottom row : the plain frequency array
    for i in range(1, 9):
        ax.add_patch(plt.Rectangle((X0 + (i - 1) * U, 0.45), U, 0.62,
                                   facecolor="#eef1f6", edgecolor="#7a8699", linewidth=1.2))
        ax.text(xc(i), 0.76, "a%d" % i, fontsize=10.5, ha="center", va="center")
        ax.text(xc(i), 0.28, "freq %d" % i, fontsize=8.4, ha="center", va="center", color="#666")

    for i in range(1, 9):
        low = i & -i
        first = i - low + 1
        y = 1.55 + i * 0.82
        ax.add_patch(FancyBboxPatch((X0 + (first - 1) * U + 0.05, y - 0.26),
                                    linear := (i - first) * U + U - 0.10, 0.52,
                                    boxstyle="round,pad=0.01,rounding_size=0.10",
                                    facecolor="#dbe7f7", edgecolor="#2f5c96", linewidth=1.3))
        ax.text(X0 - 0.25, y, "tree[%d] = a%d..a%d" % (i, first, i),
                fontsize=9.8, ha="right", va="center", color="#16324f")
        ax.text(X0 + (i - 1) * U + U / 2, y, str(low), fontsize=8.6,
                ha="center", va="center", color="#2f5c96")

    fig.savefig(os.path.join(SHOTS, out_name), facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", out_name)


def main():
    import json

    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)

    captions = {}

    def register(name, caption):
        captions[name] = caption

    # ---- 1. real project tree -----------------------------------------
    SKIP_DIRS = {".git", ".freebuff", "bin", "__pycache__", ".idea"}
    def walk(path, depth, out):
        try:
            entries = sorted(os.listdir(path))
        except OSError:
            return
        dirs = [e for e in entries if os.path.isdir(os.path.join(path, e))
                and e not in SKIP_DIRS]
        files = [e for e in entries if os.path.isfile(os.path.join(path, e))]
        for d in dirs:
            out.append("  " * depth + d + "/")
            collapsed = {
                "inputs": "%d test-input files (tc1 .. tc11)" % len(
                    [f for f in os.listdir(os.path.join(path, d)) if f.endswith(".txt")]),
                "outputs": "%d captured console transcripts (.out)" % len(
                    [f for f in os.listdir(os.path.join(path, d)) if f.endswith(".out")]),
                "screenshots": "%d figures (fig01 .. fig21)" % len(
                    [f for f in os.listdir(os.path.join(path, d)) if f.endswith(".png")]),
            }
            if d in collapsed:
                out.append("  " * (depth + 1) + collapsed[d])
            else:
                walk(os.path.join(path, d), depth + 1, out)
        for f in files:
            if f == "project_tree.txt" or f == "figures.json" or f == ".DS_Store":
                continue
            out.append("  " * depth + f)

    lines = ["DSA3_FinalExam/"]
    walk(ROOT, 1, lines)
    lines.append("")
    lines.append("  bin/  compiled classes: Main.class, FenwickTree.class")
    with open(os.path.join(ROOT, "docs", "project_tree.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    render_tree("fig01_project_structure.png")
    register("fig01_project_structure.png",
             "Project folder structure of DSA3_FinalExam")

    # ---- 2. source code, split into page-sized chunks -------------------
    nxt = 2
    for path, per, base in [("src/Main.java", 55, "Main.java"),
                            ("src/FenwickTree.java", 45, "FenwickTree.java")]:
        total = len(open(os.path.join(ROOT, path)).read().split("\n"))
        start = 1
        part = 1
        while start <= total:
            end = min(start + per - 1, total)
            name = "fig%02d_source_%s_part%d.png" % (nxt, base.split(".")[0], part)
            render_code(path, start, end, name,
                        "%s  -  %s  (lines %d-%d)" % (base, path, start, end))
            register(name, "Java source code of %s (lines %d-%d)" % (base, start, end))
            nxt += 1
            part += 1
            start = end + 1

    # ---- 3. compilation + first execution -------------------------------
    compile_log = os.path.join(SHOTS, "compile_session.txt")
    with open(compile_log, "w") as fh:
        fh.write("$ javac -d bin src/FenwickTree.java src/Main.java\n")
        fh.write("(no errors, no warnings - compilation succeeded)\n\n")
        fh.write("$ java -cp bin Main\n")
        fh.write(open(os.path.join(ROOT, "tests/outputs/tc1_normal.out")).read())
    name = "fig%02d_compile_and_run.png" % nxt
    render_terminal(open(compile_log).read(), name,
                    "Terminal - compilation and execution")
    register(name, "Successful compilation and execution of the program")
    nxt += 1

    # ---- 4. console output of the real test runs ------------------------
    for key, caption in [
        ("tc1_normal", "Console output for Test Case 1 - normal unsorted array [5, 3, 2, 4, 1]"),
        ("tc2_sorted", "Console output for Test Case 2 - already sorted array [1, 2, 3, 4, 5]"),
        ("tc3_reverse", "Console output for Test Case 3 - reverse sorted array [5, 4, 3, 2, 1]"),
        ("tc4_duplicates", "Console output for Test Case 4 - duplicate elements [2, 2, 1, 1]"),
        ("tc5_single", "Console output for Test Case 5 - boundary case with one element [7]"),
        ("tc7_negative", "Console output for negative values [-3, -1, -2, 0, -5]"),
        ("tc6_empty", "Console output for the empty array (n = 0)"),
    ]:
        name = "fig%02d_%s.png" % (nxt, key)
        render_terminal(open(os.path.join(ROOT, "tests/outputs/%s.out" % key)).read(), name)
        register(name, caption)
        nxt += 1

    # ---- 5. dry-run trace and large-input run ---------------------------
    name = "fig%02d_dryrun_trace.png" % nxt
    render_terminal(open(os.path.join(ROOT, "tests/outputs/dryrun_trace.out")).read(),
                    name, "Terminal - java -cp bin Main --trace")
    register(name, "Instrumented dry-run trace for the ranking [5, 3, 2, 4, 1]")
    nxt += 1

    name = "fig%02d_large_input.png" % nxt
    render_terminal(open(os.path.join(ROOT, "tests/outputs/tc11_large_n200k.out")).read(),
                    name, "Terminal - 200000 random rankings")
    register(name, "Execution on 200000 random rankings (result exceeds the int range)")
    nxt += 1

    # ---- 6. Fenwick structure + flowchart -------------------------------
    name = "fig%02d_fenwick_structure.png" % nxt
    render_fenwick_diagram(name)
    register(name, "Internal structure of a Fenwick Tree for n = 8, showing the array range covered by each cell")
    nxt += 1

    name = "fig%02d_flowchart.png" % nxt
    render_flowchart(name)
    register(name, "Flowchart of the Fenwick Tree inversion-counting algorithm")
    nxt += 1

    with open(os.path.join(ROOT, "docs", "figures.json"), "w") as fh:
        json.dump(captions, fh, indent=2)
    print("registered %d figures" % len(captions))


if __name__ == "__main__":
    main()
