"""
renderers.py - two output backends for the Case Study 104 report.

Both backends implement the same small API, so content.py is written once
and rendered to a Word document and to a PDF with identical text, tables,
figures and numbering.

    Renderer
      .h1(text)            chapter heading (starts a new page)
      .h2(text)            section heading
      .h3(text)            sub-section heading
      .p(text)             justified body paragraph; **bold** is supported
      .bullets(items)      bullet list
      .numbered(items)     numbered list
      .table(caption, headers, rows, widths=None, note=None)
      .code(text, caption=None)
      .figure(path, caption, width_cm)
      .pagebreak()
      .toc(entries)        table of contents (entries: level, text, page)

Heading / figure / table counters are kept by ContentBuilder in content.py,
not here, so numbering stays identical in both formats.
"""

import os
from xml.sax.saxutils import escape

# --------------------------------------------------------------------------
# shared
# --------------------------------------------------------------------------
A4_W_CM, A4_H_CM = 21.0, 29.7
MARGIN_LEFT_CM = 3.0
MARGIN_RIGHT_CM = 2.2
MARGIN_TOP_CM = 2.3
MARGIN_BOTTOM_CM = 2.2
TEXT_W_CM = A4_W_CM - MARGIN_LEFT_CM - MARGIN_RIGHT_CM     # 15.8 cm

NAVY = "1F3864"
GREY = "595959"


def bold_runs(text):
    """Split 'a **b** c' into [('a ', False), ('b', True), (' c', False)]."""
    parts = text.split("**")
    return [(chunk, i % 2 == 1) for i, chunk in enumerate(parts) if chunk != ""]


# --------------------------------------------------------------------------
# Word
# --------------------------------------------------------------------------
class DocxRenderer:
    def __init__(self, path):
        from docx import Document
        from docx.shared import Pt, Cm, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING

        self.path = path
        self.doc = Document()
        self._Pt, self._Cm, self._RGB = Pt, Cm, RGBColor

        # ---- page setup ----
        sec = self.doc.sections[0]
        sec.page_width = Cm(A4_W_CM)
        sec.page_height = Cm(A4_H_CM)
        sec.left_margin = Cm(MARGIN_LEFT_CM)
        sec.right_margin = Cm(MARGIN_RIGHT_CM)
        sec.top_margin = Cm(MARGIN_TOP_CM)
        sec.bottom_margin = Cm(MARGIN_BOTTOM_CM)

        # ---- base styles ----
        normal = self.doc.styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(11.5)
        normal.paragraph_format.line_spacing = 1.45
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        for name, size, color in (("Heading 1", 16, NAVY),
                                  ("Heading 2", 13, NAVY),
                                  ("Heading 3", 12, "2F5496")):
            st = self.doc.styles[name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.italic = False
            st.font.color.rgb = RGBColor.from_string(color)
            st.paragraph_format.space_before = Pt(10 if name != "Heading 1" else 0)
            st.paragraph_format.space_after = Pt(6)
            st.paragraph_format.keep_with_next = True
            st.paragraph_format.line_spacing = 1.2

        self._footer_enabled = False
        self._first_body = True

    # ---------------------------------------------------------------- text --
    def h1(self, text):
        if not self._first_body:
            self.doc.add_page_break()
        self._first_body = False
        p = self.doc.add_heading(text, level=1)
        p.paragraph_format.space_after = self._Pt(8)

    def h2(self, text):
        self.doc.add_heading(text, level=2)

    def h3(self, text):
        self.doc.add_heading(text, level=3)

    def p(self, text, italic=False, center=False, size=None):
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        par = self.doc.add_paragraph()
        if center:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for chunk, bold in bold_runs(text):
            run = par.add_run(chunk)
            run.bold = bold
            run.italic = italic
            if size:
                run.font.size = self._Pt(size)
        return par

    def bullets(self, items):
        for item in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = self._Pt(3)
            par.paragraph_format.line_spacing = 1.3
            for chunk, bold in bold_runs(item):
                par.add_run(chunk).bold = bold

    def numbered(self, items):
        for item in items:
            par = self.doc.add_paragraph(style="List Number")
            par.paragraph_format.space_after = self._Pt(3)
            par.paragraph_format.line_spacing = 1.3
            for chunk, bold in bold_runs(item):
                par.add_run(chunk).bold = bold

    # --------------------------------------------------------------- table --
    def table(self, caption, headers, rows, widths=None, note=None, font_size=9.5):
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement

        cap = self.doc.add_paragraph()
        cap.paragraph_format.space_before = self._Pt(8)
        cap.paragraph_format.space_after = self._Pt(4)
        cap.paragraph_format.keep_with_next = True
        run = cap.add_run(caption)
        run.bold = True
        run.font.size = self._Pt(10)

        table = self.doc.add_table(rows=1, cols=len(headers))
        table.style = "Table Grid"
        table.autofit = False
        total = TEXT_W_CM
        if widths is None:
            widths = [1.0 / len(headers)] * len(headers)
        scale = total / sum(widths)

        hdr = table.rows[0].cells
        for i, head in enumerate(headers):
            hdr[i].text = ""
            par = hdr[i].paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = self._Pt(1)
            run = par.add_run(head)
            run.bold = True
            run.font.size = self._Pt(font_size)
            run.font.name = "Calibri"
            shd = OxmlElement("w:shd")
            shd.set(qn("w:fill"), "DCE6F1")
            hdr[i]._tc.get_or_add_tcPr().append(shd)

        for row in rows:
            cells = table.add_row().cells
            for i, value in enumerate(row):
                cells[i].text = ""
                par = cells[i].paragraphs[0]
                par.paragraph_format.space_after = self._Pt(1)
                par.paragraph_format.line_spacing = 1.05
                run = par.add_run(str(value))
                run.font.size = self._Pt(font_size)
                run.font.name = "Calibri"
        for row in table.rows:
            for i, cell in enumerate(row.cells):
                cell.width = self._Cm(widths[i] * scale)
        self.doc.add_paragraph().paragraph_format.space_after = self._Pt(2)
        if note:
            p = self.doc.add_paragraph()
            p.paragraph_format.space_after = self._Pt(10)
            r = p.add_run(note)
            r.italic = True
            r.font.size = self._Pt(9)

    # ---------------------------------------------------------------- code --
    def code(self, text, caption=None):
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        if caption:
            cap = self.doc.add_paragraph()
            cap.paragraph_format.space_after = self._Pt(3)
            cap.paragraph_format.keep_with_next = True
            r = cap.add_run(caption)
            r.bold = True
            r.font.size = self._Pt(10)

        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_before = self._Pt(2)
        pf.space_after = self._Pt(10)
        pf.line_spacing = 1.0
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.left_indent = self._Cm(0.25)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F4F6F8")
        ppr = par._p.get_or_add_pPr()
        ppr.insert_element_before(
            shd, "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
            "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
            "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
            "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
            "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
            "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr",
            "w:pPrChange")

        lines = text.rstrip("\n").split("\n")
        for i, line in enumerate(lines):
            run = par.add_run(line)
            run.font.name = "Consolas"
            run.font.size = self._Pt(7.6)
            if i < len(lines) - 1:
                run.add_break()

    # -------------------------------------------------------------- figure --
    def figure(self, path, caption, width_cm=14.5):
        from PIL import Image as PILImage
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        with PILImage.open(path) as im:
            iw, ih = im.size
        max_h = 19.5
        if width_cm * ih / iw > max_h:
            width_cm = max_h * iw / ih
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = self._Pt(6)
        par.paragraph_format.space_after = self._Pt(3)
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(path, width=self._Cm(width_cm))

        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = self._Pt(12)
        r = cap.add_run(caption)
        r.italic = True
        r.font.size = self._Pt(9.5)

    def pagebreak(self):
        self.doc.add_page_break()

    # ----------------------------------------------------------- front matter
    def cover(self, lines):
        """lines: list of (text, size, bold, space_before, caps, italic)."""
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        for text, size, bold, before, italic in lines:
            par = self.doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_before = self._Pt(before)
            par.paragraph_format.space_after = self._Pt(0)
            run = par.add_run(text)
            run.bold = bold
            run.italic = italic
            run.font.size = self._Pt(size)
            run.font.name = "Times New Roman"

    def rule(self, text="", size=11):
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = self._Pt(6)
        par.paragraph_format.space_after = self._Pt(6)
        run = par.add_run(text)
        run.font.size = self._Pt(size)

    def toc(self, entries):
        """Real Word TOC field, with cached entries so it also prints."""
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT

        par = self.doc.add_paragraph()
        r = par.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "begin")
        fld.set(qn("w:dirty"), "true")
        r._r.append(fld)
        r = par.add_run()
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = ' TOC \\o "1-2" \\h \\z \\u '
        r._r.append(instr)
        r = par.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "separate")
        r._r.append(fld)

        for level, text, page in entries:
            entry = self.doc.add_paragraph()
            pf = entry.paragraph_format
            pf.space_after = self._Pt(2 if level else 4)
            pf.left_indent = self._Cm(0 if level == 0 else 0.9)
            pf.line_spacing = 1.15
            pf.tab_stops.add_tab_stop(self._Cm(TEXT_W_CM - 0.3),
                                      WD_TAB_ALIGNMENT.RIGHT, 1)
            run = entry.add_run(text)
            run.font.size = self._Pt(11 if level == 0 else 10.5)
            run.bold = (level == 0)
            run.font.name = "Times New Roman"
            entry.add_run("\t" + str(page)).font.size = self._Pt(10.5)

        end = self.doc.add_paragraph()
        r = end.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "end")
        r._r.append(fld)

        # ask Word to refresh fields (page numbers) when the file is opened
        settings = self.doc.settings.element
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        compat = settings.find(qn("w:compat"))
        if compat is not None:
            compat.addprevious(upd)
        else:
            settings.append(upd)

    def start_front_matter(self):
        """End the cover page and start the numbered part of the report."""
        self.enable_footer()

    # -------------------------------------------------------------- finish --
    def enable_footer(self):
        """Footer with the page number, applied from the current section on."""
        from docx.enum.section import WD_SECTION
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT

        new = self.doc.add_section(WD_SECTION.NEW_PAGE)
        new.left_margin = self._Cm(MARGIN_LEFT_CM)
        new.right_margin = self._Cm(MARGIN_RIGHT_CM)
        new.top_margin = self._Cm(MARGIN_TOP_CM)
        new.bottom_margin = self._Cm(MARGIN_BOTTOM_CM)
        new.footer.is_linked_to_previous = False
        par = new.footer.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.tab_stops.add_tab_stop(
            self._Cm(TEXT_W_CM - 0.2), WD_TAB_ALIGNMENT.RIGHT, 1)
        run = par.add_run("Case Study 104  |  Inversion Analysis for Rankings")
        run.font.size = self._Pt(8.5)
        run.font.name = "Calibri"
        run.font.color.rgb = self._RGB(0x59, 0x59, 0x59)
        par.add_run("\t")
        run = par.add_run("Page ")
        run.font.size = self._Pt(8.5)
        run.font.name = "Calibri"
        run.font.color.rgb = self._RGB(0x59, 0x59, 0x59)

        r = par.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "begin")
        r._r.append(fld)
        r = par.add_run()
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = " PAGE "
        r._r.append(instr)
        r = par.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "separate")
        r._r.append(fld)
        run = par.add_run("1")
        run.font.size = self._Pt(8.5)
        run.font.name = "Calibri"
        r = par.add_run()
        fld = OxmlElement("w:fldChar")
        fld.set(qn("w:fldCharType"), "end")
        r._r.append(fld)
        self._footer_enabled = True

    def save(self):
        self.doc.save(self.path)
        return self.path


# --------------------------------------------------------------------------
# PDF
# --------------------------------------------------------------------------
class PdfRenderer:
    def __init__(self, path):
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
        from reportlab.lib import colors

        self.path = path
        self.story = []
        self.heading_pages = {}
        self.colors = colors
        self.S = {
            "body": ParagraphStyle("body", fontName="Times-Roman", fontSize=11,
                                   leading=16.4, alignment=TA_JUSTIFY, spaceAfter=6),
            "bodyc": ParagraphStyle("bodyc", fontName="Times-Roman", fontSize=11,
                                    leading=16.4, alignment=TA_CENTER, spaceAfter=6),
            "h1": ParagraphStyle("H1", fontName="Times-Bold", fontSize=16, leading=21,
                                 textColor=colors.HexColor("#1F3864"),
                                 spaceBefore=0, spaceAfter=10, alignment=TA_LEFT),
            "h2": ParagraphStyle("H2", fontName="Times-Bold", fontSize=12.6, leading=17,
                                 textColor=colors.HexColor("#1F3864"),
                                 spaceBefore=10, spaceAfter=5),
            "h3": ParagraphStyle("H3", fontName="Times-BoldItalic", fontSize=11.2,
                                 leading=15, textColor=colors.HexColor("#2F5496"),
                                 spaceBefore=7, spaceAfter=3),
            "bullet": ParagraphStyle("bullet", fontName="Times-Roman", fontSize=11,
                                     leading=15.6, leftIndent=16, bulletIndent=4,
                                     spaceAfter=3),
            "code": ParagraphStyle("code", fontName="Courier", fontSize=7.2,
                                   leading=8.7, textColor=colors.HexColor("#1b1b1b")),
            "codebox": ParagraphStyle("codebox", fontName="Courier", fontSize=7.1,
                                      leading=8.6, textColor=colors.HexColor("#1b1b1b"),
                                      backColor=colors.HexColor("#F4F6F8"),
                                      borderColor=colors.HexColor("#C9D3DF"),
                                      borderWidth=0.5, borderPadding=5,
                                      spaceAfter=10),
            "cap": ParagraphStyle("cap", fontName="Times-Italic", fontSize=9,
                                  leading=12, alignment=TA_CENTER,
                                  spaceBefore=2, spaceAfter=12),
            "tcap": ParagraphStyle("tcap", fontName="Times-Bold", fontSize=9.6,
                                   leading=12, spaceBefore=8, spaceAfter=4),
            "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.2,
                                   leading=10.4),
            "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=8.2,
                                    leading=10.4, alignment=TA_CENTER),
            "note": ParagraphStyle("note", fontName="Times-Italic", fontSize=8.8,
                                   leading=11, spaceAfter=10),
            "toc0": ParagraphStyle("toc0", fontName="Times-Bold", fontSize=10.4,
                                   leading=13.6, spaceAfter=1),
            "toc1": ParagraphStyle("toc1", fontName="Times-Roman", fontSize=9.6,
                                   leading=11.6, leftIndent=15, spaceAfter=0),
        }
        self._first_body = True
        self._page_broken = True
        self.toc_obj = None

    # ---------------------------------------------------------------- text --
    def h1(self, text):
        from reportlab.platypus import PageBreak
        if not self._first_body:
            self.story.append(PageBreak())
        self._first_body = False
        from reportlab.platypus import Paragraph
        self.story.append(Paragraph(escape(text), self.S["h1"]))

    def h2(self, text):
        from reportlab.platypus import Paragraph
        self.story.append(Paragraph(escape(text), self.S["h2"]))

    def h3(self, text):
        from reportlab.platypus import Paragraph
        self.story.append(Paragraph(escape(text), self.S["h3"]))

    def _markup(self, text):
        text = escape(text)
        return text.replace("**", "<b>", 1) if text.count("**") == 0 else self._pair(text)

    @staticmethod
    def _pair(text):
        out, bold = [], False
        for chunk in text.split("**"):
            if chunk == "":
                bold = not bold
                continue
            out.append(("<b>%s</b>" % chunk) if bold else chunk)
            bold = not bold
        return "".join(out)

    def p(self, text, italic=False, center=False, size=None):
        from reportlab.platypus import Paragraph
        style = self.S["bodyc"] if center else self.S["body"]
        body = self._pair(escape(text))
        if italic:
            body = "<i>%s</i>" % body
        self.story.append(Paragraph(body, style))

    def bullets(self, items):
        from reportlab.platypus import Paragraph
        for item in items:
            self.story.append(Paragraph(self._pair(escape(item)), self.S["bullet"],
                                        bulletText="\u2022"))

    def numbered(self, items):
        from reportlab.platypus import Paragraph
        for i, item in enumerate(items, 1):
            self.story.append(Paragraph(self._pair(escape(item)), self.S["bullet"],
                                        bulletText="%d." % i))

    # --------------------------------------------------------------- table --
    def table(self, caption, headers, rows, widths=None, note=None, font_size=9.5):
        from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
        from reportlab.lib.units import cm
        from reportlab.lib import colors

        self.story.append(Paragraph(escape(caption), self.S["tcap"]))
        data = [[Paragraph(escape(str(h)), self.S["cellb"]) for h in headers]]
        for row in rows:
            data.append([Paragraph(escape(str(c)), self.S["cell"]) for c in row])

        total_w = TEXT_W_CM / 2.54 * 72
        if widths is None:
            widths = [1.0 / len(headers)] * len(headers)
        scale = total_w / sum(widths)
        col_w = [w * scale for w in widths]

        table = Table(data, colWidths=col_w, repeatRows=1, hAlign="CENTER")
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa7b8")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F6F8FB")]),
        ]))
        self.story.append(table)
        self.story.append(Spacer(1, 4))
        if note:
            self.story.append(Paragraph(escape(note), self.S["note"]))
        else:
            self.story.append(Spacer(1, 6))

    # ---------------------------------------------------------------- code --
    def code(self, text, caption=None):
        from reportlab.platypus import XPreformatted, Spacer, Paragraph

        if caption:
            self.story.append(Paragraph(escape(caption), self.S["tcap"]))
        body = escape(text.rstrip("\n")).replace("\t", "    ")
        self.story.append(XPreformatted(body, self.S["codebox"]))
        self.story.append(Spacer(1, 10))

    # -------------------------------------------------------------- figure --
    def figure(self, path, caption, width_cm=14.5):
        from reportlab.platypus import Image, Paragraph, Spacer
        from PIL import Image as PILImage
        with PILImage.open(path) as im:
            w, h = im.size
        max_h_cm = 19.8
        if width_cm * h / w > max_h_cm:
            width_cm = max_h_cm * w / h
        width = width_cm / 2.54 * 72
        height = width * h / w
        self.story.append(Spacer(1, 4))
        self.story.append(Image(path, width=width, height=height))
        self.story.append(Paragraph(escape(caption), self.S["cap"]))

    def pagebreak(self):
        from reportlab.platypus import PageBreak
        self.story.append(PageBreak())

    # ----------------------------------------------------------- front matter
    def cover(self, lines):
        from reportlab.platypus import Paragraph, Spacer
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        for text, size, bold, before, italic in lines:
            style = ParagraphStyle(
                "cover", fontName="Times-Bold" if bold else "Times-Roman",
                fontSize=size, leading=size * 1.45, alignment=TA_CENTER)
            self.story.append(Spacer(1, before))
            self.story.append(Paragraph(escape(text), style))

    def rule(self, text="", size=11):
        from reportlab.platypus import Paragraph, Spacer
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        style = ParagraphStyle("rule", fontName="Times-Roman", fontSize=size,
                               leading=size * 1.5, alignment=TA_CENTER)
        self.story.append(Spacer(1, 6))
        self.story.append(Paragraph(escape(text), style))

    def toc(self, entries):
        from reportlab.platypus.tableofcontents import TableOfContents
        self.toc_obj = TableOfContents()
        self.toc_obj.levelStyles = [self.S["toc0"], self.S["toc1"]]
        self.toc_obj.dotsMinLevel = 0
        self.story.append(self.toc_obj)

    def start_front_matter(self):
        from reportlab.platypus import PageBreak
        self.story.append(PageBreak())

    # -------------------------------------------------------------- finish --
    def enable_footer(self):
        pass

    def save(self):
        from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm

        renderer = self
        base = self

        class Doc(BaseDocTemplate):
            def __init__(self, *a, **k):
                BaseDocTemplate.__init__(self, *a, **k)

            def afterFlowable(self, flowable):
                from reportlab.platypus import Paragraph
                if isinstance(flowable, Paragraph):
                    name = flowable.style.name
                    if name in ("H1", "H2"):
                        if flowable.getPlainText().strip() == "Table of Contents":
                            return
                        level = 0 if name == "H1" else 1
                        text = flowable.getPlainText()
                        self.notify("TOCEntry", (level, text, self.page))
                        base.heading_pages[text] = self.page

        class NumberedCanvas:
            pass

        from reportlab.pdfgen import canvas as pdfcanvas

        class Numbered(pdfcanvas.Canvas):
            def __init__(self, *a, **k):
                pdfcanvas.Canvas.__init__(self, *a, **k)
                self._saved = []

            def showPage(self):
                self._saved.append(dict(self.__dict__))
                self._startPage()

            def save(self):
                total = len(self._saved)
                for state in self._saved:
                    self.__dict__.update(state)
                    if self._pageNumber > 1:
                        self.setFont("Helvetica", 7.6)
                        self.setFillColorRGB(0.35, 0.35, 0.35)
                        self.drawCentredString(
                            A4[0] / 2 - 40, 1.15 * cm,
                            "Case Study 104  |  Inversion Analysis for Rankings")
                        self.drawRightString(
                            A4[0] - MARGIN_RIGHT_CM * cm, 1.15 * cm,
                            "Page %d of %d" % (self._pageNumber, total))
                        self.setStrokeColorRGB(0.75, 0.78, 0.82)
                        self.setLineWidth(0.4)
                        self.line(MARGIN_LEFT_CM * cm, 1.5 * cm,
                                  A4[0] - MARGIN_RIGHT_CM * cm, 1.5 * cm)
                    pdfcanvas.Canvas.showPage(self)
                pdfcanvas.Canvas.save(self)

        doc = Doc(self.path, pagesize=A4,
                  leftMargin=MARGIN_LEFT_CM * cm, rightMargin=MARGIN_RIGHT_CM * cm,
                  topMargin=MARGIN_TOP_CM * cm, bottomMargin=MARGIN_BOTTOM_CM * cm,
                  title="Case Study 104 - Inversion Analysis for Rankings",
                  author="Ragini Singh (150096724023)",
                  subject="DSA III - CO4 - Fenwick Tree case study")
        frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                      id="normal", leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0)
        doc.addPageTemplates([PageTemplate(id="main", frames=[frame])])

        import io
        story = self.story
        doc.multiBuild(story, canvasmaker=Numbered)
        return self.path
