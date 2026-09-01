import sys
import re
from pathlib import Path

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable, KeepTogether
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to add 'Page X of Y' and header/footer to every page."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#4B5563"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(36, 810, "KPIT AUTOMOTIVE SIGNAL ANALYZER")
            self.drawRightString(576, 810, "DOCUMENTATION")
            self.setStrokeColor(colors.HexColor("#1E2A38"))
            self.setLineWidth(1)
            self.line(36, 804, 576, 804)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#E5E7EB"))
        self.setLineWidth(0.5)
        self.line(36, 45, 576, 45)
        
        self.setFont("Helvetica", 8)
        self.drawString(36, 32, "KPIT Automotive Signal Analyzer Documentation")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 32, page_str)
        
        self.restoreState()

def parse_md_to_pdf(md_path, pdf_path):
    print(f"Reading Markdown: {md_path}")
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    # Clean Palette
    c_primary = colors.HexColor("#0B192C")
    c_secondary = colors.HexColor("#1E2A38")
    c_text = colors.HexColor("#1F2937")
    c_code_bg = colors.HexColor("#0F172A")

    # Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        spaceAfter=10
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#374151"),
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_secondary,
        spaceBefore=18,
        spaceAfter=10,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_primary,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'H3',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=c_secondary,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=c_text,
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=16,
        bulletIndent=8,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        'Code',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#F8FAFC"),
        backColor=c_code_bg,
        borderPadding=8,
        spaceBefore=8,
        spaceAfter=10
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=c_text
    )

    story = []
    lines = content.split('\n')
    in_code_block = False
    code_lines = []
    in_table = False
    table_lines = []

    def format_inline_markdown(text):
        text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
        text = re.sub(r'`(.*?)`', r'<font face="Courier"><b>\1</b></font>', text)
        return text

    def process_table(t_lines):
        if not t_lines:
            return None
        rows_data = []
        for line in t_lines:
            if re.match(r'^\s*\|?\s*:?-+:?\s*\|', line):
                continue
            cells = [c.strip() for c in line.strip('|').split('|')]
            rows_data.append(cells)

        if not rows_data:
            return None

        table_content = []
        for r_idx, row in enumerate(rows_data):
            row_cells = []
            for cell in row:
                st = table_header_style if r_idx == 0 else table_cell_style
                row_cells.append(Paragraph(format_inline_markdown(cell), st))
            table_content.append(row_cells)

        t = Table(table_content, colWidths=None)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_secondary),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E5E7EB")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F9FAFB")]),
        ]))
        return t

    i = 0
    while i < len(lines):
        line = lines[i]

        if line.startswith('```'):
            if in_code_block:
                code_text = "\n".join(code_lines)
                code_text_clean = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(code_text_clean.replace('\n', '<br/>'), code_style))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        if '|' in line and not line.startswith('   '):
            if not in_table:
                in_table = True
                table_lines = [line]
            else:
                table_lines.append(line)
            i += 1
            continue
        else:
            if in_table:
                tbl = process_table(table_lines)
                if tbl:
                    story.append(Spacer(1, 4))
                    story.append(tbl)
                    story.append(Spacer(1, 8))
                table_lines = []
                in_table = False

        line_str = line.strip()
        if not line_str:
            i += 1
            continue

        if line_str in ['---', '***', '___']:
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E5E7EB"), spaceBefore=12, spaceAfter=12))
            i += 1
            continue

        if line_str.startswith('# '):
            story.append(Paragraph(format_inline_markdown(line_str[2:]), title_style))
        elif line_str.startswith('## '):
            story.append(Paragraph(format_inline_markdown(line_str[3:]), h1_style))
        elif line_str.startswith('### '):
            story.append(Paragraph(format_inline_markdown(line_str[4:]), h2_style))
        elif line_str.startswith('#### '):
            story.append(Paragraph(format_inline_markdown(line_str[5:]), h3_style))
        elif line_str.startswith('> '):
            story.append(Paragraph(format_inline_markdown(line_str[2:]), subtitle_style))
        elif line_str.startswith('- ') or line_str.startswith('* '):
            bullet_text = f"• {format_inline_markdown(line_str[2:])}"
            story.append(Paragraph(bullet_text, bullet_style))
        elif re.match(r'^\d+\.\s', line_str):
            story.append(Paragraph(format_inline_markdown(line_str), bullet_style))
        else:
            story.append(Paragraph(format_inline_markdown(line_str), body_style))

        i += 1

    if in_table:
        tbl = process_table(table_lines)
        if tbl:
            story.append(tbl)

    print("Building PDF...")
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF built successfully at: {pdf_path}")

if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parent
    md_file = project_dir / "README.md"
    pdf_file = project_dir / "README.pdf"
    parse_md_to_pdf(md_file, pdf_file)
