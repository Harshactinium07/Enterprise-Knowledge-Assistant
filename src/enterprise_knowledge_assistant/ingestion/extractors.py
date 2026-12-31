from pathlib import Path

import pymupdf
from docx import Document as WordDocument


def extract_pdf(file_path: Path) -> list[tuple[int, str]]:

    pages = []

    with pymupdf.open(file_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            content = page.get_text(sort=True)

            if content.strip():
                pages.append((page_number, content))

    return pages




from docx.text.paragraph import Paragraph
from docx.table import Table


def extract_docx(file_path: Path) -> str:

    document = WordDocument(file_path)

    content = []

    for block in document.iter_inner_content():

        if isinstance(block, Paragraph):

            content.append(block.text)

        elif isinstance(block, Table):

            for row in block.rows:

                row_text = " | ".join(
                    cell.text for cell in row.cells
                )

                content.append(row_text)

    return "\n".join(content)