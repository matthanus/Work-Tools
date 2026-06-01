"""Convert Claude's markdown response to a formatted .docx file"""

import re
from pathlib import Path

from docx import Document
from docx.shared import Pt


def response_to_docx(
    markdown_response: str,
    release_date: str,
    config: dict,
) -> str:
    """
    Parse Claude's markdown response and write a formatted .docx file.

    Returns the path to the saved file.
    """
    doc = Document()

    # Set default font for the Normal style
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)

    for line in markdown_response.split('\n'):
        _process_line(doc, line)

    google_drive_path = Path(config['paths']['google_drive_path'])
    filename = config['output']['filename_template'].format(release_date=release_date)
    output_path = google_drive_path / filename

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))

    return str(output_path)


def _process_line(doc: Document, line: str):
    """Add one markdown line to the document with appropriate styling."""

    # Headings
    if line.startswith('### '):
        doc.add_heading(line[4:].strip(), level=3)
        return
    if line.startswith('## '):
        doc.add_heading(line[3:].strip(), level=2)
        return
    if line.startswith('# '):
        doc.add_heading(line[2:].strip(), level=1)
        return

    # Bullet points
    if line.startswith('- '):
        para = doc.add_paragraph(style='List Bullet')
        _add_runs(para, line[2:].strip())
        return

    # Blank lines
    if not line.strip():
        doc.add_paragraph()
        return

    # Regular paragraph
    para = doc.add_paragraph()
    _add_runs(para, line.strip())


def _add_runs(paragraph, text: str):
    """Split text on **bold** markers and add formatted runs."""
    pattern = r'\*\*(.*?)\*\*'
    last_end = 0

    for match in re.finditer(pattern, text):
        if match.start() > last_end:
            paragraph.add_run(text[last_end:match.start()])
        bold_run = paragraph.add_run(match.group(1))
        bold_run.bold = True
        last_end = match.end()

    if last_end < len(text):
        paragraph.add_run(text[last_end:])
