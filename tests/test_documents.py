"""Phase 2 : cycle de vie des documents, révisions figées, propositions IA en brouillon, liens."""

import hashlib
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fssc.core import migrations as mg
from fssc.core import audit
from fssc.documents import lifecycle as lc


class DocumentLifecycleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="doc_test_"))
        self.source = self.tmp / "source"
        self.store = self.tmp / "revisions"
        self.source.mkdir()
        self.db = self.tmp / "docs.db"
        conn = sqlite3.connect(self.db)
        conn.executescript(
            "CREATE TABLE documents (rel_path TEXT PRIMARY KEY, size_bytes INTEGER);"
            "CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT, extrait TEXT, "
            "source TEXT, page INTEGER, statut TEXT DEFAULT 'à valider', PRIMARY KEY (referentiel, numero));"
            "INSERT INTO clauses (referentiel, numero, titre) VALUES ('ISO 22000:2018','7.5','Informations documentées');"
        )
        conn.commit()
        mg.migrate(conn)
        self.conn = conn
        self.rel = "2 - Procédures/PRO-HYG-01.docx"
        self.original = self.source / "2 - Procédures" / "PRO-HYG-01.docx"
        self.original.parent.mkdir()
        self.original.write_bytes(b"contenu original v1")
        os.environ["FSSC_OPERATOR"] = "Responsable qualité"
        lc.create_document(self.conn, self.rel, code="PRO-HYG-01", titre="Hygiène du personnel",
                           categorie="procédure", service="Qualité", proprietaire="Responsable qualité")

    def tearDown(self):
        os.environ.pop("FSSC_OPERATOR", None)
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _to_approved(self):
        lc.set_status(self.conn, self.rel, "UNDER_REVIEW")
        return lc.approve(self.conn, self.rel, source_root=self.source, store=self.store)

    def test_new_document_is_draft(self):
        row = self.conn.execute("SELECT statut FROM documents_managed WHERE rel_path=?", (self.rel,)).fetchone()
        self.assertEqual(row[0], "DRAFT")

    def test_invalid_transition_is_refused(self):
        with self.assertRaises(lc.LifecycleError):
            lc.set_status(self.conn, self.rel, "APPROVED")  # DRAFT cannot be approved directly

    def test_approval_freezes_a_revision_with_hash_and_copy(self):
        version = self._to_approved()
        status = self.conn.execute("SELECT statut FROM documents_managed WHERE rel_path=?", (self.rel,)).fetchone()[0]
        self.assertEqual(status, "APPROVED")
        rev = self.conn.execute(
            "SELECT version, kind, frozen, sha256, stored_path FROM document_revisions WHERE rel_path=?", (self.rel,)
        ).fetchone()
        self.assertEqual(version, rev[0])
        self.assertEqual(rev[1], "APPROVED")
        self.assertEqual(rev[2], 1)
        self.assertEqual(rev[3], hashlib.sha256(b"contenu original v1").hexdigest())
        self.assertEqual(Path(rev[4]).read_bytes(), b"contenu original v1")

    def test_approved_revision_cannot_be_modified_in_the_database(self):
        self._to_approved()
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE document_revisions SET sha256='falsifié' WHERE rel_path=?", (self.rel,))

    def test_metadata_of_approved_document_cannot_change(self):
        self._to_approved()
        with self.assertRaises(lc.LifecycleError):
            lc.update_metadata(self.conn, self.rel, titre="Nouveau titre")

    def test_approval_requires_a_configured_operator(self):
        lc.set_status(self.conn, self.rel, "UNDER_REVIEW")
        os.environ.pop("FSSC_OPERATOR", None)
        with self.assertRaises(lc.LifecycleError):
            lc.approve(self.conn, self.rel, source_root=self.source, store=self.store)

    def test_ai_proposal_is_a_draft_and_never_touches_the_original(self):
        self._to_approved()
        before = self.original.read_bytes()
        version = lc.propose_revision(
            self.conn, self.rel, proposed_text="Lavage des mains avant chaque poste.",
            explanation="Ajout de la fréquence manquante (exigence 7.5 : informations documentées).",
            author="IA", store=self.store,
        )
        self.assertEqual(self.original.read_bytes(), before)
        status = self.conn.execute("SELECT statut FROM documents_managed WHERE rel_path=?", (self.rel,)).fetchone()[0]
        self.assertEqual(status, "APPROVED", "the approved document keeps its status")
        kind, frozen = self.conn.execute(
            "SELECT kind, frozen FROM document_revisions WHERE rel_path=? AND version=?", (self.rel, version)
        ).fetchone()
        self.assertEqual((kind, frozen), ("PROPOSAL", 0))
        draft = self.conn.execute(
            "SELECT statut FROM document_revisions WHERE rel_path=? AND version=?", (self.rel, version)
        ).fetchone()
        self.assertEqual(draft[0], "DRAFT")

    def test_proposal_cannot_be_approved_without_a_configured_reviewer(self):
        self._to_approved()
        version = lc.propose_revision(self.conn, self.rel, "texte", "motif", author="IA", store=self.store)
        os.environ.pop("FSSC_OPERATOR", None)
        with self.assertRaises(lc.LifecycleError):
            lc.approve_proposal(self.conn, self.rel, version, store=self.store)

    def test_every_transition_is_logged(self):
        self._to_approved()
        actions = [r[0] for r in self.conn.execute("SELECT action FROM audit_log ORDER BY id")]
        self.assertIn("statut DRAFT -> UNDER_REVIEW", actions)
        self.assertIn("statut UNDER_REVIEW -> APPROVED", actions)

    def test_requirement_link_is_checked_and_unique(self):
        lc.link_requirement(self.conn, self.rel, "ISO 22000:2018", "7.5")
        lc.link_requirement(self.conn, self.rel, "ISO 22000:2018", "7.5")
        count = self.conn.execute("SELECT COUNT(*) FROM requirement_document_links").fetchone()[0]
        self.assertEqual(count, 1)
        with self.assertRaises(lc.LifecycleError):
            lc.link_requirement(self.conn, self.rel, "ISO 22000:2018", "9.9.9")


class MigrationThreeTest(unittest.TestCase):
    def test_tables_are_created_and_migration_is_idempotent(self):
        tmp = Path(tempfile.mkdtemp(prefix="mig3_"))
        try:
            conn = sqlite3.connect(tmp / "m.db")
            conn.execute("CREATE TABLE documents (rel_path TEXT PRIMARY KEY)")
            mg.migrate(conn)
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertTrue({"documents_managed", "document_revisions", "requirement_document_links"} <= tables)
            self.assertEqual(mg.migrate(conn), [])
            conn.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
