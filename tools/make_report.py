#!/usr/bin/env python3
"""
make_report.py - builds the DOCX and PDF versions of the Case Study 104 report.

Three passes:
  1. a recording pass collects the figure/table/heading numbering,
  2. the PDF is built (reportlab resolves its own table of contents),
  3. the Word file is built using the page numbers measured by the PDF pass.

Run:  /tmp/dsavenv/bin/python tools/make_report.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from content import Content                      # noqa: E402
from renderers import DocxRenderer, PdfRenderer  # noqa: E402


class Recorder:
    """Collects numbering and headings without writing anything."""

    def __init__(self):
        self.calls = 0

    def h1(self, *a, **k):
        self.calls += 1

    def h2(self, *a, **k):
        self.calls += 1

    def h3(self, *a, **k):
        self.calls += 1

    def p(self, *a, **k):
        self.calls += 1

    def bullets(self, *a, **k):
        pass

    def numbered(self, *a, **k):
        pass

    def table(self, *a, **k):
        self.calls += 1

    def code(self, *a, **k):
        self.calls += 1

    def figure(self, *a, **k):
        self.calls += 1

    def pagebreak(self, *a, **k):
        pass

    def cover(self, *a, **k):
        pass

    def rule(self, *a, **k):
        pass

    def toc(self, *a, **k):
        pass

    def start_front_matter(self, *a, **k):
        pass

    def enable_footer(self, *a, **k):
        pass

    def save(self):
        return None


def main():
    docs = os.path.join(ROOT, "docs")
    os.makedirs(docs, exist_ok=True)

    # ---- pass 1: numbering ------------------------------------------------
    probe = Content(Recorder())
    probe.build()
    meta = {
        "figmap": probe.figmap,
        "tabmap": probe.tabmap,
        "figs": probe.figs,
        "tabs": probe.tabs,
        "headings": probe.headings,
    }
    print("collected %d figures, %d tables, %d headings"
          % (len(probe.figs), len(probe.tabs), len(probe.headings)))

    # ---- pass 2: PDF ------------------------------------------------------
    pdf_path = os.path.join(docs, "Inversion_Analysis_for_Rankings_CaseStudy104.pdf")
    pdf = PdfRenderer(pdf_path)
    Content(pdf, meta).build()
    pdf.save()
    pages = dict(pdf.heading_pages)
    print("PDF written:", pdf_path)

    # ---- pass 3: DOCX -----------------------------------------------------
    docx_path = os.path.join(docs, "Inversion_Analysis_for_Rankings_CaseStudy104.docx")
    docx = DocxRenderer(docx_path)
    Content(docx, meta).build(toc_pages=pages)
    docx.save()
    print("DOCX written:", docx_path)

    for path in (pdf_path, docx_path):
        print("%-70s %8.1f KB" % (os.path.basename(path), os.path.getsize(path) / 1024))


if __name__ == "__main__":
    main()
