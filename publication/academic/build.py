"""Render one academic manuscript source to accessible HTML, JSON and PDF review editions."""

import argparse
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "output/publication/academic"
PDF_OUT = ROOT / "output/pdf/chi-garp-ra-001-methods-draft.pdf"


def title(item):
    return item["title"].strip()


def citations(text):
    return re.sub(r"\[(\d+)\]",r'<a href="#ref-\1">[\1]</a>',escape(text))


def section_figures(item, section):
    figures = {figure["id"]: figure for figure in item.get("figure_plan", [])}
    return [figures[number] for number in section.get("figures", [])]


def caption(figure):
    label = f'Table {figure["table_number"]}' if "table_number" in figure else (
        f'Figure {figure.get("figure_number", figure["id"])}')
    return f'{label}. {figure["caption"]}. {figure["note"]}'


def table_rows(figure):
    if "endpoint_table" in figure:
        record = json.loads((ROOT / figure["endpoint_table"]["source"]).read_text())
        columns = ["Enrolled assignment", "A result", "C result", "Calls A / C", "Wall s A / C"]
        rows = []
        for assignment in record["assignments"]:
            if assignment["stage"] != "enrolled_feasibility" or len(assignment["arms"]) != 2:
                continue
            arms = {arm["arm"]: arm for arm in assignment["arms"]}
            states = [None if arms[arm]["endpoint"] is None else arms[arm]["endpoint"]["valid_within_budget"]
                      for arm in "AC"]
            values = [{True: "Valid", False: "Not valid", None: "Unknown"}[state] for state in states]
            calls = " / ".join(str(arms[arm]["resources"]["tool_invocations_admitted"]) for arm in "AC")
            times = " / ".join(f'{arms[arm]["resources"]["controller_wall_seconds"]:.1f}' for arm in "AC")
            rows.append([assignment["family"].replace("-", " ").capitalize(), *values, calls, times])
        return columns, rows, [133, 69, 69, 80, 100]

    if "resource_table" not in figure:
        return ["Stage", "Purpose"], figure["rows"], [155, 296]

    spec = figure["resource_table"]
    record = json.loads((ROOT / spec["source"]).read_text())
    assignments = {item["assignment_id"]: item for item in record["assignments"]}
    columns = ["Evidence stage", "Arm", "Input", "Cached", "Uncached", "Output", "Calls", "Wall s"]
    rows = []
    for selected in spec["assignments"]:
        for arm in assignments[selected["id"]]["arms"]:
            r = arm["resources"]
            values = [f'{r[key]:,}' for key in ("input_tokens", "cached_input_tokens",
                                                "uncached_input_tokens", "output_tokens",
                                                "tool_invocations_admitted")]
            rows.append([selected["label"], arm["arm"], *values, f'{r["controller_wall_seconds"]:.3f}'])
    return columns, rows, [92, 34, 60, 55, 61, 55, 42, 52]


def concept_drawing(spec):
    from reportlab.graphics.shapes import Drawing, Line, Path as Curve, String
    from reportlab.lib.colors import HexColor

    ink = HexColor("#142a47")
    gold = HexColor("#8c642b")
    drawing = Drawing(451, 154)
    drawing.add(String(27, 139, spec["y_label"], fillColor=ink, fontName="Helvetica-Bold", fontSize=10))
    drawing.add(Line(27, 42, 427, 42, strokeColor=ink, strokeWidth=.7))
    drawing.add(Line(27, 42, 27, 125, strokeColor=ink, strokeWidth=.7))
    curve = Curve(strokeColor=gold, strokeWidth=2.2, fillColor=None)
    curve.moveTo(35, 57)
    curve.curveTo(104, 76, 158, 118, 228, 118)
    curve.curveTo(294, 118, 353, 82, 422, 57)
    drawing.add(curve)
    for label, x, anchor in zip(spec["levels"], (27, 227, 427), ("start", "middle", "end")):
        drawing.add(String(x, 27, label, fillColor=ink, fontName="Helvetica", fontSize=9, textAnchor=anchor))
    drawing.add(String(227, 8, spec["x_label"], fillColor=ink, fontName="Helvetica-Bold",
                       fontSize=10, textAnchor="middle"))
    return drawing


def input_drawing(spec):
    from reportlab.graphics.shapes import Drawing, Line, Rect, String
    from reportlab.lib.colors import HexColor

    record = json.loads((ROOT / spec["source"]).read_text())
    assignments = {item["assignment_id"]: item for item in record["assignments"]}
    observations = [(f'{item["label"]} {arm["arm"]}', arm["resources"])
                    for item in spec["assignments"] for arm in assignments[item["id"]]["arms"]]
    ink, cached, uncached = (HexColor(v) for v in ("#142a47", "#517594", "#bb8b40"))
    drawing = Drawing(451, 154)
    left = 110
    maximum = max(r["input_tokens"] for _, r in observations)
    upper = ((maximum + 49999) // 50000) * 50000
    scale = 323 / upper
    for tick in range(0, upper + 1, 100000):
        x = left + tick * scale
        drawing.add(Line(x, 35, x, 125, strokeColor=HexColor("#dadde1"), strokeWidth=.6))
        drawing.add(String(x, 23, f"{tick // 1000}k" if tick else "0",
                           fontName="Helvetica", fontSize=8, fillColor=ink, textAnchor="middle"))
    for (label, r), y in zip(observations, (112, 93, 67, 48)):
        drawing.add(String(5, y + 1, label, fontName="Helvetica", fontSize=9, fillColor=ink))
        widths = [r["cached_input_tokens"] * scale, r["uncached_input_tokens"] * scale]
        drawing.add(Rect(left, y, widths[0], 10, fillColor=cached, strokeColor=None))
        drawing.add(Rect(left + widths[0], y, widths[1], 10, fillColor=uncached, strokeColor=None))
    for x, label, color in ((110, "Cached input", cached), (218, "Uncached input", uncached)):
        drawing.add(Rect(x, 138, 11, 8, fillColor=color, strokeColor=None))
        drawing.add(String(x + 16, 138, label, fontName="Helvetica", fontSize=8, fillColor=ink))
    drawing.add(String(271, 6, "Provider-reported input tokens", fontName="Helvetica-Bold",
                       fontSize=9, fillColor=ink, textAnchor="middle"))
    return drawing


def chart(figure):
    if "concept" in figure:
        return concept_drawing(figure["concept"]), figure["concept"]["description"]
    if "input_plot" in figure:
        return input_drawing(figure["input_plot"]), figure["input_plot"]["description"]
    return None


def html_figure(figure):
    plotted = chart(figure)
    if plotted:
        from reportlab.graphics.renderSVG import drawToString

        drawing = drawToString(plotted[0])
        svg = drawing[drawing.index("<svg"):]
        svg = svg.replace("<svg", '<svg aria-hidden="true" focusable="false"', 1)
        body = f'<div class="concept" role="img" aria-label="{escape(plotted[1], quote=True)}">{svg}</div>'
    else:
        headers, values, _ = table_rows(figure)
        head = "".join(f'<th scope="col">{escape(value)}</th>' for value in headers)
        rows = "".join("<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row) + "</tr>" for row in values)
        body = (f'<div class="table-scroll"><table><thead><tr>{head}</tr></thead>'
                f'<tbody>{rows}</tbody></table></div>')
    return f'<figure><figcaption>{escape(caption(figure))}</figcaption>{body}</figure>'


def html(item):
    heading = escape(title(item))
    nav = "".join(f'<li><a href="#section-{i}">{i}. {escape(section["title"])}</a></li>'
                  for i,section in enumerate(item["sections"],1))
    blocks = []
    for i, section in enumerate(item["sections"],1):
        content = [f'<section id="section-{i}"><h2>{i}. {escape(section["title"])}</h2>']
        for j, part in enumerate([section, *section.get("subsections", [])]):
            if j:
                content.append(f'<h3 id="section-{i}-{j}">{i}.{j}. {escape(part["title"])}</h3>')
            content.extend(f"<p>{citations(p)}</p>" for p in part["paragraphs"])
            content.extend(html_figure(figure) for figure in section_figures(item, part))
        blocks.append("".join([*content, "</section>"]))
    abstract = "".join(f"<p><strong>{escape(r['label'])}.</strong> {escape(r['text'])}</p>" for r in item["abstract"])
    references = "".join(f'<li id="ref-{r["id"]}">{escape(r["text"])} <a href="{escape(r["url"],quote=True)}">Source</a></li>'
                         for r in item["references"])
    marks = "".join(
        f'<img src="{escape(name,quote=True)}" alt="{escape(item[key],quote=True)} seal">'
        for key,name in item["marks"].items() if name)
    info = escape(item["article_id"])+" · Revision "+escape(item["revision"])+" · "+escape(item["draft_date"])
    institution, programme = escape(item["institution"]), escape(item["programme"])
    authors = escape(", ".join(item["author_names"]) or item["authors_note"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{heading}</title><link rel="stylesheet" href="template.css">
</head><body><main id="article"><header class="mast">{marks}<div><strong>{institution}</strong><span>{programme}</span></div></header>
<p class="meta">{info}</p><p class="status">{escape(item["status"])}</p><h1>{heading}</h1>
<p class="subtitle">{escape(item["subtitle"])}</p><p>{authors}</p>
<section class="abstract"><h2>Abstract</h2>{abstract}<p><strong>Keywords.</strong> {escape(", ".join(item["keywords"]))}</p></section>
<nav aria-label="Article sections"><ul>{nav}<li><a href="#references">References</a></li></ul></nav>
{"".join(blocks)}
<section id="references"><h2>References</h2><ol>{references}</ol></section>
<p class="citation">Internal reference. {institution}, {info}. Assigned publication date and permanent URL pending.</p>
<p><a href="manuscript.json">Machine-readable manuscript</a> · <a href="reproducibility-review.zip">Internal review supplement</a></p>
</main></body></html>
"""


def pdf(item, destination):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    navy=colors.HexColor("#142a47")
    gold=colors.HexColor("#9a7a43")
    pale=colors.HexColor("#f5efe2")
    body=ParagraphStyle("Body", fontName="Times-Roman", fontSize=11, leading=14,
                        textColor=navy, spaceAfter=7, alignment=TA_LEFT)
    small=ParagraphStyle("Small",parent=body,fontName="Helvetica",fontSize=9,leading=12)
    header=ParagraphStyle("Title",parent=body,fontName="Times-Bold",fontSize=29,leading=32,spaceAfter=12)
    h2=ParagraphStyle("Heading",parent=body,fontName="Times-Bold",fontSize=15,leading=19,
                      spaceBefore=11,spaceAfter=5,keepWithNext=True)
    h3=ParagraphStyle("Subheading",parent=h2,fontSize=12,leading=15)
    abstract=ParagraphStyle("Abstract",parent=body,fontSize=10.4,leading=13.7,spaceAfter=7)
    def p(value,style=body):
        return Paragraph(escape(value),style)
    content=[]
    for key,name in item["marks"].items():
        if name:
            logo=Image(str(HERE/"assets"/name),width=49,height=49)
            logo.hAlign="LEFT"
            content.append(logo)
    content += [p(f'{item["institution"]} / {item["programme"]}',small),
                p(f'{item["article_id"]} · Revision {item["revision"]} · {item["draft_date"]}',small),
                Table([[p(item["status"],small)]],colWidths=[451],style=TableStyle([
                    ("BACKGROUND",(0,0),(-1,-1),pale),("LINEBEFORE",(0,0),(0,0),3,gold)])),
                Spacer(1,13),p(item["title"],header),p(item["subtitle"],h2),
                p(", ".join(item["author_names"]) or item["authors_note"],small),p("Abstract",h2)]
    content.extend(Paragraph(f"<b>{escape(entry['label'])}.</b> {escape(entry['text'])}",abstract)
                   for entry in item["abstract"])
    content.append(p("Keywords. " + ", ".join(item["keywords"]),small))
    for i,section in enumerate(item["sections"],1):
        content.append(p(f"{i}. {section['title']}",h2))
        for j, part in enumerate([section, *section.get("subsections", [])]):
            if j:
                content.append(p(f"{i}.{j}. {part['title']}", h3))
            content.extend(p(value) for value in part["paragraphs"])
            for figure in section_figures(item, part):
                plotted = chart(figure)
                if plotted:
                    visual = plotted[0]
                else:
                    headers, values, widths = table_rows(figure)
                    if "resource_table" in figure or "endpoint_table" in figure:
                        values = [headers, *values]
                    rows = [[p(value, small) for value in row] for row in values]
                    visual = Table(rows,colWidths=widths,style=TableStyle([
                        ("BACKGROUND",(0,0),(-1,-1),pale),("LINEBELOW",(0,0),(-1,-1),.3,gold),
                        ("VALIGN",(0,0),(-1,-1),"TOP")]))
                content.append(KeepTogether([Spacer(1, 4), p(caption(figure), small), visual]))
    content.append(p("References",h2))
    for entry in item["references"]:
        url=escape(entry["url"],quote=True)
        content.append(Paragraph(f'{entry["id"]}. {escape(entry["text"])} '
                                 f'<a href="{url}" color="#284e70">Source</a>',small))
    def frame(canvas, doc):
        width,height=A4
        canvas.saveState()
        canvas.setFillColor(navy)
        canvas.rect(56,height-40,width-112,3,fill=1,stroke=0)
        canvas.setStrokeColor(gold)
        canvas.line(56,43,width-56,43)
        canvas.setFont("Helvetica",8)
        canvas.drawString(56,28,f'{item["article_id"]}  /  Internal manuscript')
        canvas.drawRightString(width-56,28,str(doc.page))
        canvas.restoreState()
    destination.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(destination),pagesize=A4,leftMargin=67,rightMargin=67,topMargin=55,bottomMargin=58,
                          title=item["title"],subject=item["status"],invariant=True)
    doc.build(content,onFirstPage=frame,onLaterPages=frame)


def supplement(output, source, item):
    review = item["review_archive"]
    content = {"README.txt": (review["instructions"] + "\n").encode(), "manuscript.json": source.read_bytes()}
    for name in review["paths"]:
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or path.relative_to(ROOT).as_posix() != name or name in content or name == "SHA256SUMS":
            raise ValueError(f"Invalid review archive path: {name}")
        content[name] = path.read_bytes()
    signed="".join(f"{sha256(data).hexdigest()}  {name}\n" for name,data in sorted(content.items()))
    content["SHA256SUMS"]=signed.encode()
    with ZipFile(output,"w") as archive:
        for name,data in sorted(content.items()):
            entry=ZipInfo(name,date_time=(2026,12,2,0,0,0))
            archive.writestr(entry,data,compress_type=ZIP_DEFLATED,compresslevel=9)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=HERE/"manuscript.json")
    parser.add_argument("--output",type=Path,default=OUT)
    parser.add_argument("--pdf",type=Path,default=PDF_OUT)
    args=parser.parse_args()
    item=json.loads(args.source.read_bytes())
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/"index.html").write_text(html(item))
    copyfile(args.source,args.output/"manuscript.json")
    copyfile(HERE/"template.css",args.output/"template.css")
    for mark in filter(None,item["marks"].values()):
        copyfile(HERE/"assets"/mark,args.output/mark)
    pdf(item,args.pdf)
    supplement(args.output/"reproducibility-review.zip", args.source, item)


if __name__ == "__main__":
    main()
