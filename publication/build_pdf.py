"""Render the controlled Volume I manuscript as a consultation PDF."""

import json
import os
import subprocess
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "standard/volume-i.md"
TARGET = ROOT / "output/pdf/garp-volume-i-consultation-draft.pdf"
INK = colors.HexColor("#142d37")
ACCENT = colors.HexColor("#225b5d")
LIGHT = colors.HexColor("#eaf3f2")
RULE = colors.HexColor("#a1b7b9")
PAPER_WIDTH, PAPER_HEIGHT = A4
MARGIN = 55
WIDTH = PAPER_WIDTH - 2 * MARGIN


def fonts():
    folder = Path("/System/Library/Fonts/Supplemental")
    paths = {
        "VolumeText": "Arial.ttf",
        "VolumeBold": "Arial Bold.ttf",
        "VolumeItalic": "Arial Italic.ttf",
        "VolumeBoldItalic": "Arial Bold Italic.ttf",
        "VolumeTitle": "Georgia.ttf",
    }
    if any(not (folder / path).exists() for path in paths.values()):
        return "Helvetica", "Helvetica-Bold", "Times-Roman"
    for name, path in paths.items():
        pdfmetrics.registerFont(TTFont(name, str(folder / path)))
    pdfmetrics.registerFontFamily(
        "VolumeText", normal="VolumeText", bold="VolumeBold",
        italic="VolumeItalic", boldItalic="VolumeBoldItalic",
    )
    return "VolumeText", "VolumeBold", "VolumeTitle"


TEXT, BOLD, TITLE = fonts()
BODY = ParagraphStyle(
    "Body", fontName=TEXT, fontSize=10.4, leading=14.5,
    spaceAfter=8, textColor=INK, alignment=TA_LEFT,
    allowWidows=0, allowOrphans=0,
)
PART = ParagraphStyle(
    "Part", parent=BODY, fontName=TITLE, fontSize=26, leading=32,
    spaceAfter=15, textColor=ACCENT, keepWithNext=True,
)
CHAPTER = ParagraphStyle(
    "Chapter", parent=BODY, fontName=TITLE, fontSize=17, leading=22,
    spaceBefore=9, spaceAfter=9, keepWithNext=True,
)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9.4, leading=13, spaceAfter=0)
CELL_HEAD = ParagraphStyle("Cell head", parent=CELL, fontName=BOLD)
TOC = ParagraphStyle("Contents entry", parent=BODY, fontSize=9.5, leading=14, spaceAfter=5)
TOC_PART = ParagraphStyle(
    "Contents part", parent=TOC, fontName=BOLD, textColor=ACCENT,
    spaceBefore=9, spaceAfter=6,
)
FRONT_TITLE = ParagraphStyle(
    "Title page", parent=BODY, fontName=TITLE, fontSize=31, leading=37, spaceAfter=14,
)
FRONT_SUBTITLE = ParagraphStyle(
    "Subtitle", parent=BODY, fontName=TITLE, fontSize=17, leading=23, spaceAfter=20,
)


def text(value):
    return escape(value.replace("\u2014", "-").replace("\u2013", "-").replace("\u2011", "-"))


def inlines(nodes):
    output = []
    for node in nodes:
        kind, data = node["t"], node.get("c")
        if kind == "Str":
            output.append(text(data))
        elif kind in {"Space", "SoftBreak"}:
            output.append(" ")
        elif kind == "LineBreak":
            output.append("<br/>")
        elif kind in {"Emph", "Strong"}:
            tag = "i" if kind == "Emph" else "b"
            output.append(f"<{tag}>{inlines(data)}</{tag}>")
        elif kind == "Link":
            label = inlines(data[1])
            target = data[2][0]
            if target.startswith(("https://", "http://", "#")):
                label = f'<link href="{escape(target, quote=True)}" color="#225b5d">{label}</link>'
            output.append(label)
        elif kind == "Code":
            output.append(text(data[1]))
        else:
            raise ValueError(f"Unsupported PDF inline {kind}")
    return "".join(output)


def table_for(data):
    _, caption, columns, header, bodies, footer = data
    rows = [*header[1]]
    for _, _, subheader, body in bodies:
        rows.extend(subheader + body)
    rows.extend(footer[1])
    cells = []
    for index, (_, row) in enumerate(rows):
        formatted = []
        for _, _, rowspan, colspan, content in row:
            if (rowspan, colspan) != (1, 1):
                raise ValueError("The PDF renderer requires rectangular manuscript tables")
            cell = "<br/>".join(inlines(block["c"]) for block in content)
            style = CELL_HEAD if index < len(header[1]) else CELL
            formatted.append(Paragraph(cell, style))
        cells.append(formatted)
    fractions = [0.25, 0.75] if len(columns) == 2 else [1 / len(columns)] * len(columns)
    table = LongTable(
        cells, colWidths=[(WIDTH - 12) * ratio for ratio in fractions],
        repeatRows=len(header[1]), hAlign="LEFT", spaceBefore=3, spaceAfter=9,
    )
    table.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f7f9f8")]),
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, RULE),
    ]))
    narrative = [Paragraph(inlines(block["c"]), BODY) for block in caption[1]]
    return [*narrative, table]


def cover(canvas, _):
    canvas.setFillColor(INK)
    canvas.rect(0, 0, PAPER_WIDTH, PAPER_HEIGHT, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#99c9c4"))
    canvas.rect(MARGIN, 742, 58, 4, fill=1, stroke=0)
    canvas.setFont(BOLD, 12)
    canvas.drawString(MARGIN, 711, "GARP INSTITUTE")
    canvas.setFillColor(colors.white)
    canvas.setFont(TITLE, 48)
    canvas.drawString(MARGIN, 552, "Good Agentic")
    canvas.drawString(MARGIN, 493, "Research Practices")
    canvas.setFont(TITLE, 29)
    canvas.drawString(MARGIN, 443, "Volume I")
    canvas.setFillColor(colors.HexColor("#d0e7e4"))
    canvas.setFont(TEXT, 17)
    canvas.drawString(MARGIN, 361, "Fundamental Principles, Governance")
    canvas.drawString(MARGIN, 335, "and Scientific Assurance")
    canvas.setStrokeColor(colors.HexColor("#6b9798"))
    canvas.line(MARGIN, 155, PAPER_WIDTH - MARGIN, 155)
    canvas.setFillColor(colors.white)
    canvas.setFont(BOLD, 12)
    canvas.drawString(MARGIN, 128, "FIRST EDITION, 2026")
    canvas.setFont(TEXT, 11)
    canvas.drawString(MARGIN, 104, "Consultation draft 0.1")
    canvas.drawString(MARGIN, 81, "Maastricht, The Netherlands")


def page(canvas, doc):
    canvas.setStrokeColor(RULE)
    canvas.line(MARGIN, PAPER_HEIGHT - 41, PAPER_WIDTH - MARGIN, PAPER_HEIGHT - 41)
    canvas.line(MARGIN, 45, PAPER_WIDTH - MARGIN, 45)
    canvas.setFont(TEXT, 8.5)
    canvas.setFillColor(ACCENT)
    canvas.drawString(MARGIN, PAPER_HEIGHT - 31, "GARP INSTITUTE  /  VOLUME I")
    canvas.drawString(MARGIN, 30, "GARP-VOL-I  /  CONSULTATION DRAFT 0.1")
    canvas.drawRightString(PAPER_WIDTH - MARGIN, 30, str(doc.page - 1))


def chapter_contents(headers):
    columns = [[], []]
    side = 0
    for header in headers:
        level, (anchor, _, _), label = header["c"]
        rendered = inlines(label)
        if anchor == "part-c-scientific-execution":
            side = 1
        style = TOC_PART if level == 1 else TOC
        columns[side].append(Paragraph(f'<link href="#{anchor}">{rendered}</link>', style))
    contents = Table([columns], colWidths=[(WIDTH - 12) / 2] * 2, hAlign="LEFT")
    contents.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return contents


def build():
    source = json.loads(subprocess.check_output(
        ["pandoc", "-f", "markdown", "-t", "json", str(SOURCE)],
    ))
    title = inlines(source["meta"]["title"]["c"])
    subtitle = inlines(source["meta"]["subtitle"]["c"])
    edition = inlines(source["meta"]["date"]["c"])
    headers = [block for block in source["blocks"] if block["t"] == "Header"]
    flow = [
        Spacer(1, 1), PageBreak(), Spacer(1, 34),
        Paragraph(title, FRONT_TITLE), Paragraph(subtitle, FRONT_SUBTITLE),
        Paragraph(edition, TOC_PART),
    ]
    first_part = True
    for block in source["blocks"]:
        kind, data = block["t"], block["c"]
        if kind == "Header":
            level, (anchor, _, _), label = data
            if level == 1:
                if first_part:
                    flow.extend([
                        Spacer(1, 9), Paragraph("Contents", CHAPTER),
                        chapter_contents(headers),
                    ])
                    first_part = False
                flow.append(PageBreak())
                style = PART
            else:
                flow.append(CondPageBreak(135 if anchor != "revision-history" else 85))
                style = CHAPTER
            flow.append(Paragraph(f'<a name="{anchor}"/>{inlines(label)}', style))
        elif kind in {"Para", "Plain"}:
            flow.append(Paragraph(inlines(data), BODY))
        elif kind == "Table":
            flow.extend(table_for(data))
        else:
            raise ValueError(f"Unsupported PDF block {kind}")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    date = datetime(2026, 12, 1, tzinfo=timezone.utc)
    os.environ["SOURCE_DATE_EPOCH"] = str(int(date.timestamp()))
    doc = SimpleDocTemplate(
        str(TARGET), pagesize=A4, topMargin=55, bottomMargin=58,
        leftMargin=MARGIN, rightMargin=MARGIN, invariant=True,
        title="Good Agentic Research Practices - Volume I",
        author="GARP Institute",
        subject="Fundamental Principles, Governance and Scientific Assurance",
    )
    doc.build(flow, onFirstPage=cover, onLaterPages=page)
    print(TARGET)


if __name__ == "__main__":
    build()
