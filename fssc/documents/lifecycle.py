"""Cycle de vie des documents : DRAFT -> UNDER_REVIEW -> APPROVED -> OBSOLETE.

Règles :
- Le fichier d'origine n'est jamais modifié ni supprimé. À l'approbation, une copie figée et son
  empreinte SHA-256 sont conservées dans `data/revisions/`.
- Un document approuvé ne change pas de métadonnées. Une proposition (y compris celle de l'IA)
  crée une révision en brouillon ; elle n'écrase rien.
- Toute action d'approbation exige un opérateur configuré (FSSC_OPERATOR), jamais une valeur par défaut.
- Chaque transition est écrite dans `audit_log`.
"""

import hashlib
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from fssc.core import audit

PROJECT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = Path(r"D:\8-FSSC 22000 UOM 2026")
REVISIONS = PROJECT / "data" / "revisions"

STATUSES = ("DRAFT", "UNDER_REVIEW", "APPROVED", "OBSOLETE")
TRANSITIONS = {
    "DRAFT": {"UNDER_REVIEW"},
    "UNDER_REVIEW": {"DRAFT", "APPROVED"},
    "APPROVED": {"OBSOLETE"},
    "OBSOLETE": set(),
}
EDITABLE_STATUSES = {"DRAFT", "UNDER_REVIEW"}
METADATA_FIELDS = {"titre", "categorie", "service", "proprietaire"}


class LifecycleError(ValueError):
    pass


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _status(conn: sqlite3.Connection, rel_path: str) -> str:
    row = conn.execute("SELECT statut FROM documents_managed WHERE rel_path=?", (rel_path,)).fetchone()
    if row is None:
        raise LifecycleError(f"document non géré : {rel_path}")
    return row[0]


def _reviewer() -> str:
    operator = audit.operator()
    if operator == audit.NOT_CONFIGURED:
        raise LifecycleError("opérateur non configuré : définir la variable FSSC_OPERATOR avant d'approuver")
    return operator


def _next_version(conn: sqlite3.Connection, rel_path: str) -> int:
    row = conn.execute("SELECT COALESCE(MAX(version), 0) FROM document_revisions WHERE rel_path=?",
                       (rel_path,)).fetchone()
    return row[0] + 1


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def create_document(conn, rel_path, code, titre, categorie=None, service=None, proprietaire=None):
    conn.execute(
        "INSERT INTO documents_managed (rel_path, code, titre, categorie, service, proprietaire, statut, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, 'DRAFT', ?)",
        (rel_path, code, titre, categorie, service, proprietaire, _now()),
    )
    audit.log_action(conn, "créer document", "documents_managed", None, f"{code} {rel_path}")
    conn.commit()


def update_metadata(conn, rel_path, **fields):
    status = _status(conn, rel_path)
    if status not in EDITABLE_STATUSES:
        raise LifecycleError(f"métadonnées figées : statut {status}")
    unknown = set(fields) - METADATA_FIELDS
    if unknown:
        raise LifecycleError(f"champs non modifiables : {sorted(unknown)}")
    for field, value in fields.items():
        conn.execute(f"UPDATE documents_managed SET {field}=? WHERE rel_path=?", (value, rel_path))
    audit.log_action(conn, "modifier métadonnées", "documents_managed", None,
                     f"{rel_path} : {', '.join(sorted(fields))}")
    conn.commit()


def set_status(conn, rel_path, new_status):
    """Move a document along the lifecycle. APPROVED is reached only through approve()."""
    if new_status == "APPROVED":
        raise LifecycleError("utiliser approve() pour approuver un document")
    current = _status(conn, rel_path)
    if new_status not in TRANSITIONS[current]:
        raise LifecycleError(f"transition refusée : {current} -> {new_status}")
    conn.execute("UPDATE documents_managed SET statut=? WHERE rel_path=?", (new_status, rel_path))
    audit.log_action(conn, f"statut {current} -> {new_status}", "documents_managed", None, rel_path)
    conn.commit()


def approve(conn, rel_path, source_root=SOURCE_ROOT, store=REVISIONS):
    """Approve a document under review: freeze a copy of the current file, with its hash."""
    reviewer = _reviewer()
    if _status(conn, rel_path) != "UNDER_REVIEW":
        raise LifecycleError("seul un document en revue peut être approuvé")
    code = conn.execute("SELECT code FROM documents_managed WHERE rel_path=?", (rel_path,)).fetchone()[0]
    source = Path(source_root) / rel_path
    if not source.is_file():
        raise LifecycleError(f"fichier source introuvable : {source}")
    data = source.read_bytes()  # read only; the original is never written
    version = _next_version(conn, rel_path)
    target = Path(store) / code / f"v{version}_approuvee{source.suffix}"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    conn.execute(
        "INSERT INTO document_revisions (rel_path, version, kind, statut, created_at, author, summary, "
        "sha256, stored_path, frozen) VALUES (?, ?, 'APPROVED', 'APPROVED', ?, ?, ?, ?, ?, 1)",
        (rel_path, version, _now(), reviewer, "version figée à l'approbation", _sha256(data), str(target)),
    )
    conn.execute("UPDATE documents_managed SET statut='APPROVED' WHERE rel_path=?", (rel_path,))
    audit.log_action(conn, "statut UNDER_REVIEW -> APPROVED", "documents_managed", None,
                     f"{rel_path} version {version}")
    conn.commit()
    return version


def propose_revision(conn, rel_path, proposed_text, explanation, author, store=REVISIONS):
    """Store a proposed text as a DRAFT revision. The document status and file do not change."""
    if _status(conn, rel_path) == "OBSOLETE":
        raise LifecycleError("document obsolète : pas de proposition")
    code = conn.execute("SELECT code FROM documents_managed WHERE rel_path=?", (rel_path,)).fetchone()[0]
    version = _next_version(conn, rel_path)
    data = proposed_text.encode("utf-8")
    target = Path(store) / code / f"v{version}_proposition.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    conn.execute(
        "INSERT INTO document_revisions (rel_path, version, kind, statut, created_at, author, summary, "
        "sha256, stored_path, frozen) VALUES (?, ?, 'PROPOSAL', 'DRAFT', ?, ?, ?, ?, ?, 0)",
        (rel_path, version, _now(), author, explanation, _sha256(data), str(target)),
    )
    audit.log_action(conn, f"proposition v{version} par {author}", "documents_managed", None, rel_path)
    conn.commit()
    return version


def approve_proposal(conn, rel_path, version, store=REVISIONS):
    """A person accepts a proposal. The official file is NOT changed: it must be updated by hand."""
    reviewer = _reviewer()
    row = conn.execute(
        "SELECT kind, statut FROM document_revisions WHERE rel_path=? AND version=?", (rel_path, version)
    ).fetchone()
    if row is None or row[0] != "PROPOSAL" or row[1] != "DRAFT":
        raise LifecycleError("seule une proposition en brouillon peut être approuvée")
    conn.execute(
        "UPDATE document_revisions SET statut='APPROVED', frozen=1, summary=COALESCE(summary,'') || ? "
        "WHERE rel_path=? AND version=?",
        (f" | acceptée par {reviewer} le {_now()}", rel_path, version),
    )
    audit.log_action(conn, f"proposition v{version} approuvée", "documents_managed", None,
                     f"{rel_path} ; fichier officiel non modifié, mise à jour manuelle requise")
    conn.commit()


def link_requirement(conn, rel_path, referentiel, numero):
    _status(conn, rel_path)
    exists = conn.execute("SELECT 1 FROM clauses WHERE referentiel=? AND numero=?",
                          (referentiel, numero)).fetchone()
    if exists is None:
        raise LifecycleError(f"exigence inconnue : {referentiel} {numero}")
    cur = conn.execute(
        "INSERT OR IGNORE INTO requirement_document_links (referentiel, numero, rel_path, created_at) "
        "VALUES (?, ?, ?, ?)",
        (referentiel, numero, rel_path, _now()),
    )
    if cur.rowcount:
        audit.log_action(conn, "lier exigence", "requirement_document_links", None,
                         f"{referentiel} {numero} -> {rel_path}")
    conn.commit()
