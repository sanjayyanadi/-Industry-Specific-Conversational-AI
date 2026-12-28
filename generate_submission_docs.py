"""Generate DOCX and PPTX versions of the research documentation."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt


ROOT = Path(__file__).resolve().parent
DOC_DIR = ROOT / "documentation"


def markdown_to_docx(source: Path, output: Path) -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(11)

    for style_name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        if style_name in styles:
            styles[style_name].font.name = "Aptos Display"

    header = section.header.paragraphs[0]
    header.text = "Industry-Specific Conversational AI"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    in_code = False
    table_rows: list[list[str]] | None = None
    for raw_line in source.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if line.startswith("```"):
            in_code = not in_code
            continue

        if line.startswith("| ") and line.endswith(" |"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if all(set(cell) <= {"-", ":"} for cell in cells):
                continue
            if table_rows is None:
                table_rows = [cells]
            else:
                table_rows.append(cells)
            continue

        if table_rows is not None:
            table = document.add_table(rows=0, cols=len(table_rows[0]))
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for row_index, cells in enumerate(table_rows):
                row = table.add_row()
                for column, text in enumerate(cells):
                    row.cells[column].text = text
                    row.cells[column].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    if row_index == 0:
                        for run in row.cells[column].paragraphs[0].runs:
                            run.bold = True
            table_rows = None
            document.add_paragraph()

        if in_code:
            paragraph = document.add_paragraph()
            paragraph.style = "No Spacing"
            run = paragraph.add_run(line)
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            continue

        if not line:
            continue
        if line.startswith("# ") and "## " not in line:
            paragraph = document.add_heading(line[2:], level=1)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            document.add_paragraph(line[2:], style="List Bullet")
        elif line.startswith("| ") and line.endswith(" |"):
            document.add_paragraph(line, style="Intense Quote")
        elif line.startswith("**") and line.endswith("**"):
            paragraph = document.add_paragraph()
            paragraph.add_run(line.strip("*")).bold = True
        else:
            document.add_paragraph(line)

    document.save(output)


def add_text_slide(prs, title: str, bullets: list[str]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    body = slide.placeholders[1].text_frame
    body.clear()
    for index, bullet in enumerate(bullets):
        paragraph = body.paragraphs[0] if index == 0 else body.add_paragraph()
        paragraph.text = bullet
        paragraph.level = 0
        paragraph.font.size = PptxPt(22)


def build_presentation(output: Path) -> None:
    prs = Presentation()
    prs.slide_width = PptxInches(13.333)
    prs.slide_height = PptxInches(7.5)

    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = "Industry-Specific Conversational AI"
    title_slide.placeholders[1].text = (
        "Conversational AI Research\n"
        "Sanjay Y | Almabetter | 23 December 2026"
    )

    add_text_slide(prs, "Research Purpose", [
        "Problem: repetitive, fragmented admissions enquiries",
        "Industry: higher education admissions",
        "Bot extends the previous NLP chatbot project",
        "Research question: can LoRA improve FAQ answers?",
    ])
    add_text_slide(prs, "Industry Context", [
        "Fees, eligibility, deadlines, documents, accommodation",
        "Seasonal demand and inconsistent channels",
        "Conversational access improves speed",
        "The bot supports users; staff retain final authority",
    ])
    add_text_slide(prs, "Literature and Research Gap", [
        "Transformers and instruction-tuned language models",
        "LoRA enables parameter-efficient adaptation",
        "RAG grounds answers in changing documents",
        "Gap: focused, topic-held-out admissions baseline",
    ])
    add_text_slide(prs, "Methodology", [
        "Base: Qwen2.5-1.5B-Instruct",
        "Adaptation: LoRA",
        "Split complete topics using seed 42",
        "Evaluate ROUGE-L, BERTScore, human correctness",
    ])
    add_text_slide(prs, "Dataset", [
        "24 fictional FAQ records",
        "12 topics",
        "20 training records",
        "2 validation and 2 test records",
    ])
    add_text_slide(prs, "Training Configuration", [
        "LoRA rank 8 and alpha 16",
        "Query, key, value, and output projections",
        "Learning rate 2e-4",
        "25 epochs with early stopping",
    ])
    add_text_slide(prs, "Evaluation Design", [
        "Generate base-model answers",
        "Generate LoRA-tuned answers",
        "Measure ROUGE-L and BERTScore",
        "Manually label factual correctness",
    ])
    add_text_slide(prs, "Demonstration", [
        "Ask a tuition question",
        "Ask a deadline or document question",
        "Ask an out-of-domain question",
        "Observe concise or refusal behaviour",
    ])
    add_text_slide(prs, "Results Status", [
        "Dataset: 24 records / 12 topics",
        "LoRA run: 7 epochs / early stopped",
        "ROUGE-L: base 0.120; LoRA 0.572",
        "BERTScore: base 0.837; LoRA 0.939",
        "Factual correctness: 0/2 for both",
        "100-test: 3/100 base; 7/100 LoRA heuristic factual",
    ])
    add_text_slide(prs, "Discussion and Implications", [
        "LoRA is practical for compact domain adaptation",
        "Fine-tuning does not create authoritative facts",
        "Textual similarity improved, but factual errors remained",
        "Retrieval is required for changing policies",
        "Topic-level splitting controls overlap leakage",
    ])
    add_text_slide(prs, "Limitations and Ethics", [
        "Fictional and tiny dataset",
        "Very small held-out test",
        "No source retrieval",
        "Privacy, transparency, accessibility, and human escalation",
    ])
    add_text_slide(prs, "Future Work", [
        "Use institution-approved data",
        "Add RAG and citations",
        "Expand multilingual and human evaluation",
        "Compare LoRA, RAG, and RAG+LoRA",
    ])
    add_text_slide(prs, "Conclusion", [
        "Reproducible admissions FAQ pipeline",
        "LoRA provides a compact adaptation baseline",
        "Human oversight remains essential",
        "Production requires retrieval and verified sources",
    ])
    add_text_slide(prs, "Questions", [
        "What is the main contribution?",
        "How was the research gap identified?",
        "How does industry context shape the design?",
        "What are the limitations?",
        "How would you strengthen publication or production?",
    ])

    prs.save(output)


if __name__ == "__main__":
    DOC_DIR.mkdir(parents=True, exist_ok=True)
    markdown_to_docx(
        DOC_DIR / "Research_Paper.md",
        DOC_DIR / "Research_Paper.docx",
    )
    build_presentation(DOC_DIR / "Presentation.pptx")
    print("Created Research_Paper.docx and Presentation.pptx")
