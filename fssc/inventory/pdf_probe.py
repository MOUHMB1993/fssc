"""Read-only probe: how many pages of each PDF contain no text (likely scans).

Each PDF is opened read-only, inspected, and closed before the next one.
"""

from pathlib import Path
from typing import List

import fitz  # PyMuPDF

MIN_TEXT_CHARS = 20


def probe_pdfs(source_root: Path, rel_paths: List[str]) -> List[dict]:
    results = []
    for rel in rel_paths:
        path = source_root / rel
        entry = {"rel_path": rel, "pages": 0, "pages_without_text": 0, "status": "ok"}
        try:
            doc = fitz.open(str(path))
            try:
                if doc.needs_pass:
                    entry["status"] = "encrypted"
                else:
                    entry["pages"] = doc.page_count
                    entry["pages_without_text"] = sum(
                        1 for page in doc if len(page.get_text().strip()) < MIN_TEXT_CHARS
                    )
            finally:
                doc.close()
        except Exception:
            entry["status"] = "error"
        results.append(entry)
    return results
