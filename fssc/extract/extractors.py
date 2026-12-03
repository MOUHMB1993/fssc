"""Text extraction, one passage per page, sheet or slide. Files are opened read-only."""

import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator
from xml.etree import ElementTree

import docx
import fitz  # PyMuPDF
import openpyxl
from pptx import Presentation


@dataclass(frozen=True)
class Passage:
    location: str  # "page 3", "feuille Contrôles", "diapositive 2", "document"
    text: str


def _pdf(path: Path) -> Iterator[Passage]:
    doc = fitz.open(str(path))
    try:
        for index, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                yield Passage(f"page {index}", text)
    finally:
        doc.close()


def _docx(path: Path) -> Iterator[Passage]:
    document = docx.Document(str(path))
    lines = [p.text for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                lines.append(" | ".join(cells))
    if lines:
        yield Passage("document", "\n".join(lines))


def _xlsx(path: Path) -> Iterator[Passage]:
    workbook = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    try:
        for sheet in workbook.worksheets:
            lines = []
            for row in sheet.iter_rows(values_only=True):
                cells = [str(v).strip() for v in row if v is not None and str(v).strip()]
                if cells:
                    lines.append(" | ".join(cells))
            if lines:
                yield Passage(f"feuille {sheet.title}", "\n".join(lines))
    finally:
        workbook.close()


def _pptx(path: Path) -> Iterator[Passage]:
    presentation = Presentation(str(path))
    for index, slide in enumerate(presentation.slides, start=1):
        lines = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                text = shape.text_frame.text.strip()
                if text:
                    lines.append(text)
        if lines:
            yield Passage(f"diapositive {index}", "\n".join(lines))


_VISIO_PAGE = re.compile(r"^visio/pages/page\d+\.xml$")


def _vsdx(path: Path) -> Iterator[Passage]:
    """Visio files are ZIP archives; each page's shape text lives in visio/pages/pageN.xml."""
    with zipfile.ZipFile(str(path)) as archive:
        pages = sorted(
            (n for n in archive.namelist() if _VISIO_PAGE.match(n)),
            key=lambda n: int(re.search(r"(\d+)", n.rsplit("/", 1)[1]).group(1)),
        )
        for index, name in enumerate(pages, start=1):
            root = ElementTree.fromstring(archive.read(name))
            texts = [
                " ".join("".join(t.itertext()).split())
                for t in root.iter()
                if t.tag.endswith("}Text")
            ]
            texts = [t for t in texts if t]
            if texts:
                yield Passage(f"page {index}", "\n".join(texts))


_BY_EXTENSION = {
    ".pdf": _pdf,
    ".docx": _docx,
    ".xlsx": _xlsx,
    ".xlsm": _xlsx,
    ".pptx": _pptx,
    ".vsdx": _vsdx,
}


def extract(path: Path) -> Iterator[Passage]:
    """Yield passages of a file. Raises ValueError for unsupported extensions."""
    extension = path.suffix.lower()
    handler = _BY_EXTENSION.get(extension)
    if handler is None:
        raise ValueError(f"Format non géré par l'extraction directe : {extension}")
    yield from handler(path)
