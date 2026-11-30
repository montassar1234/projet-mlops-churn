"""Met en page le rapport Markdown en PDF pour le rendu étudiant."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("ArialBold", "C:/Windows/Fonts/arialbd.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="ArialBold")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Rapport", fontName="Arial", fontSize=12, leading=19, spaceAfter=10))
styles.add(ParagraphStyle(name="TitreRapport", parent=styles["Rapport"], fontName="ArialBold", fontSize=17, leading=22, spaceAfter=18))
styles.add(ParagraphStyle(name="SectionRapport", parent=styles["Rapport"], fontName="ArialBold", fontSize=13, leading=17, spaceBefore=13, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="CodeRapport", parent=styles["Rapport"], fontName="Courier", fontSize=8, leading=11))


def format_text(text):
    # Le rapport utilise uniquement des paires ** pour les passages en gras.
    parts = escape(text.strip()).split("**")
    return "".join(f"<b>{part}</b>" if i % 2 else part for i, part in enumerate(parts)).replace("`", "")


def footer(canvas, document):
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(19 * cm, 1.2 * cm, f"Page {document.page}")


def main():
    lines = (ROOT / "RAPPORT_TECHNIQUE.md").read_text(encoding="utf-8").splitlines()
    story, paragraph, code = [], [], None
    i = 0

    def flush():
        if paragraph:
            story.append(Paragraph(format_text(" ".join(paragraph)), styles["Rapport"]))
            paragraph.clear()

    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("```"):
            flush()
            if code is None:
                code = []
            else:
                story.append(Preformatted("\n".join(code), styles["CodeRapport"]))
                story.append(Spacer(1, 8))
                code = None
        elif code is not None:
            code.append(lines[i])
        elif line.startswith("| "):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(set(x) <= set("-: ") for x in cells):
                    rows.append([Paragraph(format_text(x), styles["Rapport"]) for x in cells])
                i += 1
            table = Table(rows, colWidths=[5.4 * cm, 3.5 * cm, 3.2 * cm, 3.4 * cm], repeatRows=1)
            table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5edf7")),
                                       ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                                       ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(table)
            continue
        elif line.startswith("# "):
            flush(); story.append(Paragraph(format_text(line[2:]), styles["TitreRapport"]))
        elif line.startswith("## "):
            flush(); story.append(Paragraph(format_text(line[3:]), styles["SectionRapport"]))
        elif line.startswith("- "):
            flush(); story.append(Paragraph("• " + format_text(line[2:]), styles["Rapport"]))
        elif not line:
            flush()
        else:
            paragraph.append(line)
            if lines[i].endswith("  "):
                flush()
        i += 1
    flush()
    output = ROOT / "Rapport_technique_MLOps.pdf"
    SimpleDocTemplate(str(output), pagesize=(21 * cm, 29.7 * cm), leftMargin=2.1 * cm,
                      rightMargin=2.1 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm).build(
                          story, onFirstPage=footer, onLaterPages=footer)
    print(f"Rapport créé : {output}")


if __name__ == "__main__":
    main()

