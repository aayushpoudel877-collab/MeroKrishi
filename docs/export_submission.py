"""Export the editable FYP report and presentation drafts."""

from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches as SlideInches, Pt as SlidePt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "fyp-submission"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def plain(line: str) -> str:
    return LINK.sub(r"\1", line).replace("**", "").replace("`", "")


def page_numbers(section, numbering: str) -> None:
    section.footer.is_linked_to_previous = False
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)
    element = OxmlElement("w:pgNumType")
    element.set(qn("w:fmt"), numbering)
    element.set(qn("w:start"), "1")
    section._sectPr.append(element)


def report() -> None:
    document = Document()
    section = document.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.5)
    section.right_margin = section.top_margin = section.bottom_margin = Inches(1)
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    for name, size in [("Title", 16), ("Heading 1", 14), ("Heading 2", 12)]:
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
    document.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    mode = "cover"
    lines = (ROOT / "docs/FYP_REPORT_DRAFT.md").read_text(encoding="utf-8").splitlines()
    for raw in lines:
        line = plain(raw.strip())
        if not line:
            continue
        if line == "## Preliminary pages":
            page_numbers(document.add_section(WD_SECTION.NEW_PAGE), "lowerRoman")
            mode = "preliminary"
            for label in [
                "Recommendation", "Certification", "Declaration of authenticity",
                "Acknowledgements", "Table of contents", "List of figures",
                "List of tables", "Abbreviations and acronyms",
            ]:
                document.add_heading(label, level=2)
                if label == "Table of contents":
                    field = OxmlElement("w:fldSimple")
                    field.set(qn("w:instr"), 'TOC \\o "1-2" \\h \\z \\u')
                    document.add_paragraph()._p.append(field)
                else:
                    document.add_paragraph("[Insert approved or verified material.]")
            continue
        if line.startswith("Insert the resource centre"):
            continue
        if line == "## CHAPTER 1 INTRODUCTION":
            page_numbers(document.add_section(WD_SECTION.NEW_PAGE), "decimal")
        if line.startswith("## "):
            heading = line[3:]
            paragraph = document.add_heading(heading, level=1)
            if heading.startswith("CHAPTER ") and heading != "CHAPTER 1 INTRODUCTION":
                paragraph.paragraph_format.page_break_before = True
            mode = heading
        elif line.startswith("# "):
            document.add_heading(line[2:], level=0).alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            paragraph = document.add_paragraph(line.replace("*", ""))
            if mode == "cover":
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if mode in {"Executive summary", "References"}:
                paragraph.paragraph_format.line_spacing = 1
            if mode == "References":
                paragraph.paragraph_format.left_indent = Inches(0.5)
                paragraph.paragraph_format.first_line_indent = Inches(-0.5)

    images = ROOT / "demo-screenshots"
    for index, (filename, caption) in enumerate([
        ("market-prices.png", "Kalimati wholesale market history"),
        ("historical-forecast.png", "Historical persistence forecast"),
        ("crop-advice.png", "Crop recommendation with benchmark model scores"),
        ("nepali-mobile.png", "Nepali mobile dashboard"),
    ], start=1):
        image = images / filename
        if image.is_file():
            document.add_picture(str(image), width=Inches(4.8 if index < 4 else 2.5))
            document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(f"Figure A.{index}. {caption}")
            run.italic = True
            run.font.size = Pt(10)
    document.save(OUTPUT / "MeroKrishi-FYP-Report-Draft.docx")


def presentation() -> None:
    deck = Presentation()
    deck.slide_width = SlideInches(13.333)
    deck.slide_height = SlideInches(7.5)
    content = (ROOT / "docs/FYP_PRESENTATION.md").read_text(encoding="utf-8")
    for section in re.split(r"^## ", content, flags=re.M)[1:]:
        title, *body = section.splitlines()
        slide = deck.slides.add_slide(deck.slide_layouts[1])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("F4F7F2")
        slide.shapes.title.text = title.split(" · ", 1)[-1]
        title_font = slide.shapes.title.text_frame.paragraphs[0].font
        title_font.size = SlidePt(36)
        title_font.bold = True
        title_font.color.rgb = RGBColor.from_string("194535")
        frame = slide.placeholders[1].text_frame
        for index, line in enumerate(line[2:] for line in body if line.startswith("- ")):
            paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
            paragraph.text = plain(line)
            paragraph.font.size = SlidePt(24)
            paragraph.font.color.rgb = RGBColor.from_string("17382A")
            paragraph.space_after = SlidePt(14)

    for filename, title in [
        ("crop-advice.png", "Crop recommendation"),
        ("historical-forecast.png", "Historical price demonstration"),
    ]:
        image = ROOT / "demo-screenshots" / filename
        if image.is_file():
            slide = deck.slides.add_slide(deck.slide_layouts[5])
            slide.shapes.title.text = title
            from PIL import Image

            with Image.open(image) as screenshot:
                width_px, height_px = screenshot.size
            width = min(11.7, 5.7 * width_px / height_px)
            slide.shapes.add_picture(str(image), SlideInches((13.333 - width) / 2), SlideInches(1.45),
                                     width=SlideInches(width))
    deck.save(OUTPUT / "MeroKrishi-FYP-Presentation-Draft.pptx")


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    report()
    presentation()
