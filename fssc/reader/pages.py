"""Lecture des documents indexés, page par page (lecture seule).

- La liste vient de la table « documents » ; seuls les PDF sans erreur sont proposés.
- Le texte d'une page vient de la table « passages » (location « page N »).
- L'image d'une page est rendue depuis le fichier source avec PyMuPDF ; le fichier n'est jamais écrit.
- Un chemin hors du dossier source est refusé.
"""

import os
import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple


class ReaderError(ValueError):
    pass


def list_documents(conn: sqlite3.Connection) -> List[Tuple[str, int]]:
    """(rel_path, nombre de passages) des PDF indexés sans erreur, triés par chemin."""
    return [
        (r[0], int(r[1] or 0))
        for r in conn.execute(
            "SELECT rel_path, passages FROM documents "
            "WHERE lower(rel_path) LIKE '%.pdf' AND (error IS NULL OR error = '') "
            "ORDER BY rel_path")
    ]


def page_count(conn: sqlite3.Connection, rel_path: str) -> int:
    """Plus grand numéro de page indexé pour ce document (0 si aucun)."""
    best = 0
    for (location,) in conn.execute("SELECT location FROM passages WHERE rel_path = ?", (rel_path,)):
        parts = str(location).split()
        if len(parts) == 2 and parts[0] == "page" and parts[1].isdigit():
            best = max(best, int(parts[1]))
    return best


def page_text(conn: sqlite3.Connection, rel_path: str, number: int) -> str:
    """Texte indexé de la page (chaîne vide si absent)."""
    row = conn.execute(
        "SELECT text FROM passages WHERE rel_path = ? AND location = ?", (rel_path, f"page {number}")).fetchone()
    return row[0] if row else ""


def source_file(source_root: Path, rel_path: str) -> Path:
    """Chemin absolu du fichier, refusé s'il sort du dossier source."""
    root = Path(source_root).resolve()
    path = (root / rel_path).resolve()
    if root != path and root not in path.parents:
        raise ReaderError("chemin hors du dossier source")
    if path.is_file():
        return path
    if os.name == "nt" and not str(path).startswith("\\\\?\\"):
        long_path = Path("\\\\?\\" + str(path))  # chemins de plus de 260 caractères
        if long_path.is_file():
            return long_path
    raise ReaderError("fichier introuvable dans le dossier source : " + rel_path)


def render_page(source_root: Path, rel_path: str, number: int, dpi: int = 110) -> bytes:
    """Image PNG de la page ; le fichier est ouvert en lecture seule."""
    import fitz  # PyMuPDF

    path = source_file(source_root, rel_path)
    doc = fitz.open(str(path))
    try:
        if not 1 <= number <= doc.page_count:
            raise ReaderError(f"page hors limites (1 à {doc.page_count})")
        pix = doc[number - 1].get_pixmap(dpi=dpi)
        return pix.tobytes("png")
    finally:
        doc.close()
