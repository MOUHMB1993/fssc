import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from fssc.core import audit, backup as bk, confidentiality, migrations as mg, restore, startup
from fssc.evidence import registry as reg


def _make_db(path: Path, rows: int = 3) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE documents (rel_path TEXT, passages INTEGER)")
    conn.execute("CREATE TABLE passages (text TEXT, rel_path TEXT, location TEXT)")
    conn.execute("CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT)")
    for i in range(rows):
        conn.execute("INSERT INTO documents VALUES (?, ?)", (f"doc{i}.pdf", 1))
        conn.execute("INSERT INTO passages VALUES (?, ?, ?)", (f"texte {i}", f"doc{i}.pdf", "page 1"))
    conn.execute("INSERT INTO clauses VALUES ('ISO', '9.3', 'Revue')")
    conn.commit()
    conn.close()


def _counts(path: Path) -> tuple:
    conn = sqlite3.connect(str(path))
    try:
        return tuple(conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                     for t in ("documents", "passages", "clauses"))
    finally:
        conn.close()


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = self._tmp / "fssc.db"
        _make_db(self.db)
        self.log_patch = mock.patch.object(bk, "LOG_FILE", self._tmp / "logs" / "backup.log")
        self.log_patch.start()

    def tearDown(self):
        self.log_patch.stop()
        shutil.rmtree(self._tmp, ignore_errors=True)


class MigrationTest(_Base):
    def _conn(self, path=None):
        conn = sqlite3.connect(str(path or self.db))
        return conn

    def test_existing_database_starts_at_version_zero_and_migrates(self):
        conn = self._conn()
        self.assertEqual(mg.current_version(conn), 0)
        self.assertEqual(mg.migrate(conn), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23])
        self.assertEqual(mg.current_version(conn), 23)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertIn("audit_log", tables)
        cols = {r[1] for r in conn.execute("PRAGMA table_info(evidence_links)")} if "evidence_links" in tables else set()
        conn.close()

    def test_migration_is_idempotent(self):
        conn = self._conn()
        mg.migrate(conn)
        self.assertEqual(mg.migrate(conn), [])
        self.assertEqual(mg.current_version(conn), 23)
        conn.close()

    def test_failed_migration_is_rolled_back_and_recorded(self):
        def ok(c):
            c.execute("CREATE TABLE t_ok (x INTEGER)")

        def broken(c):
            c.execute("CREATE TABLE t_partial (x INTEGER)")
            raise RuntimeError("erreur volontaire")

        plan = [mg.Migration(1, "ok", ok), mg.Migration(2, "cassée", broken)]
        conn = self._conn()
        with self.assertRaises(mg.MigrationError):
            mg.migrate(conn, plan)
        self.assertEqual(mg.current_version(conn), 1)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertIn("t_ok", tables)
        self.assertNotIn("t_partial", tables)
        status = mg.status(conn, plan)
        self.assertEqual(status["last_failure"][0], 2)
        self.assertIn("erreur volontaire", status["last_failure"][3])
        conn.close()

    def test_interrupted_attempt_blocks_migration(self):
        conn = self._conn()
        conn.execute(mg.META_SQL)
        conn.execute("INSERT INTO schema_migrations (version, name, status, started_at) "
                     "VALUES (1, 'x', 'running', '2026-12-03T10:00:00')")
        conn.commit()
        with self.assertRaises(mg.MigrationError):
            mg.migrate(conn)
        self.assertEqual(mg.current_version(conn), 0)
        conn.close()

    def test_migration_keeps_business_data(self):
        before = _counts(self.db)
        conn = self._conn()
        mg.migrate(conn)
        conn.close()
        self.assertEqual(_counts(self.db), before)


class BackupTest(_Base):
    def setUp(self):
        super().setUp()
        self.daily = self._tmp / "backups" / "daily"
        self.pre = self._tmp / "backups" / "pre_migration"

    def test_daily_backup_created_once_per_day(self):
        first = bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), folder=self.daily)
        self.assertIsNotNone(first)
        self.assertEqual(first.name, "fssc_daily_2026-12-03.db")
        second = bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), folder=self.daily)
        self.assertIsNone(second)
        self.assertEqual(len(list(self.daily.glob("*.db"))), 1)

    def test_backup_is_consistent_and_verified(self):
        created = bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), folder=self.daily)
        bk.verify(created)
        self.assertEqual(_counts(created), _counts(self.db))

    def test_corrupt_backup_fails_verification(self):
        bad = self._tmp / "bad.db"
        bad.write_bytes(b"ceci n'est pas une base sqlite" * 100)
        with self.assertRaises(bk.BackupError):
            bk.verify(bad)

    def test_rotation_keeps_last_ten_daily_backups(self):
        self.daily.mkdir(parents=True)
        for day in range(1, 13):
            (self.daily / f"fssc_daily_2026-11-{day:02d}.db").write_bytes(b"x")
        bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), keep=10, folder=self.daily)
        names = sorted(p.name for p in self.daily.glob("*.db"))
        self.assertEqual(len(names), 10)
        self.assertEqual(names[-1], "fssc_daily_2026-12-03.db")
        self.assertNotIn("fssc_daily_2026-11-01.db", names)

    def test_pre_migration_copies_are_not_pruned_by_daily_rotation(self):
        self.pre.mkdir(parents=True)
        keep_me = self.pre / "fssc_pre_migration_v1_20261203_100000.db"
        keep_me.write_bytes(b"x")
        for day in range(1, 13):
            (self.daily.parent / "daily").mkdir(parents=True, exist_ok=True)
            (self.daily / f"fssc_daily_2026-11-{day:02d}.db").write_bytes(b"x")
        bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), keep=1, folder=self.daily)
        self.assertTrue(keep_me.exists())

    def test_pre_migration_backup_is_created_before_migration(self):
        pre = bk.backup_before_migration(1, self.db, self.pre)
        self.assertTrue(pre.exists())
        self.assertIn("pre_migration_v1", pre.name)

    def test_copy_never_overwrites_existing_backup(self):
        target = self._tmp / "same.db"
        bk.copy_database(self.db, target)
        with self.assertRaises(bk.BackupError):
            bk.copy_database(self.db, target)

    def test_missing_source_returns_none_without_error(self):
        self.assertIsNone(bk.ensure_daily_backup(self._tmp / "absent.db", folder=self.daily))

    def test_active_database_is_untouched_by_backup(self):
        before = self.db.read_bytes()
        bk.ensure_daily_backup(self.db, today=date(2026, 12, 3), folder=self.daily)
        self.assertEqual(self.db.read_bytes(), before)

    def test_startup_is_idempotent(self):
        first = startup.run_startup(self.db, daily_folder=self.daily, pre_folder=self.pre)
        self.assertIsNotNone(first["daily_backup"])
        self.assertEqual(first["migrated"], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23])
        self.assertEqual(len(list(self.pre.glob("*.db"))), 1)
        second = startup.run_startup(self.db, daily_folder=self.daily, pre_folder=self.pre)
        self.assertIsNone(second["daily_backup"])
        self.assertEqual(second["migrated"], [])
        self.assertEqual(len(list(self.pre.glob("*.db"))), 1)


class RestoreTest(_Base):
    def setUp(self):
        super().setUp()
        self.safety = self._tmp / "backups" / "pre_restore"

    def test_restore_requires_confirmation(self):
        backup = self._tmp / "b.db"
        bk.copy_database(self.db, backup)
        with self.assertRaises(restore.RestoreError):
            restore.restore(backup, self.db, confirm=False, safety_folder=self.safety)

    def test_restore_replaces_database_and_keeps_safety_copy(self):
        backup = self._tmp / "b.db"
        bk.copy_database(self.db, backup)
        conn = sqlite3.connect(str(self.db))
        conn.execute("DELETE FROM passages")
        conn.commit()
        conn.close()
        self.assertEqual(_counts(self.db)[1], 0)
        safety = restore.restore(backup, self.db, confirm=True, safety_folder=self.safety)
        self.assertEqual(_counts(self.db), _counts(backup))
        self.assertEqual(_counts(safety)[1], 0)  # the safety copy keeps the state before restore

    def test_failed_restore_leaves_database_untouched(self):
        corrupt = self._tmp / "corrompu.db"
        corrupt.write_bytes(b"pas une base" * 200)
        before = self.db.read_bytes()
        with self.assertRaises(restore.RestoreError):
            restore.restore(corrupt, self.db, confirm=True, safety_folder=self.safety)
        self.assertEqual(self.db.read_bytes(), before)

    def test_backup_without_core_tables_is_refused(self):
        other = self._tmp / "autre.db"
        conn = sqlite3.connect(str(other))
        conn.execute("CREATE TABLE seule (x INTEGER)")
        conn.commit()
        conn.close()
        before = self.db.read_bytes()
        with self.assertRaises(restore.RestoreError):
            restore.restore(other, self.db, confirm=True, safety_folder=self.safety)
        self.assertEqual(self.db.read_bytes(), before)


class ConfidentialityTest(unittest.TestCase):
    def test_contract_names_are_detected(self):
        self.assertTrue(confidentiality.is_contractual("data/converted/SARL SOBCO Contrat QUALIPRO- LICENCE.docx"))
        self.assertTrue(confidentiality.is_contractual("Cahier_des_charges_logiciel_qualité_complet.docx"))
        self.assertTrue(confidentiality.is_contractual("7/Contrat Warehousing SOBCO PALMARY.docx"))
        self.assertFalse(confidentiality.is_contractual("data/converted/sgs2025/car_2025.txt"))
        self.assertFalse(confidentiality.is_contractual("Revue de Direction SMQSDA SOBCO 2025.pdf"))

    def test_converted_contract_files_are_listed_and_originals_untouched(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            conv = tmp / "data" / "converted" / "sgs2025"
            conv.mkdir(parents=True)
            (conv / "SARL SOBCO Contrat QUALIPRO- LICENCE.docx").write_bytes(b"contrat")
            (conv / "car_2025.txt").write_text("ok", encoding="utf-8")
            found = confidentiality.converted_contract_files(tmp)
            self.assertEqual(len(found), 1)
            self.assertTrue((conv / "SARL SOBCO Contrat QUALIPRO- LICENCE.docx").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gitignore_excludes_contracts_and_secrets(self):
        text = (Path(bk.PROJECT) / ".gitignore").read_text(encoding="utf-8")
        for pattern in ("data/", "backups/", "*.db", ".env", "logs/", ".venv/", "*contrat*", "*licence*"):
            self.assertIn(pattern, text, pattern)


class AuditTrailTest(_Base):
    def setUp(self):
        super().setUp()
        reg.init_schema(sqlite3.connect(str(self.db)))
        self.conn = sqlite3.connect(str(self.db))
        self.conn.execute("CREATE TABLE IF NOT EXISTS clauses (referentiel TEXT, numero TEXT, titre TEXT)")
        self.link = reg.propose_link(self.conn, "ISO 22000:2018", "9.3", "rev.pdf", "p. 2")

    def tearDown(self):
        self.conn.close()
        super().tearDown()

    def _log(self):
        self.conn.execute(audit.SCHEMA)
        return self.conn.execute("SELECT operator, action, entity_id FROM audit_log ORDER BY id").fetchall()

    def test_confirmation_is_logged_with_default_operator(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FSSC_OPERATOR", None)
            reg.confirm_link(self.conn, self.link, "2026-01-01", "document", "")
        rows = self._log()
        self.assertEqual(rows[-1], (audit.NOT_CONFIGURED, "confirmer", self.link))

    def test_operator_name_comes_from_environment(self):
        with mock.patch.dict(os.environ, {"FSSC_OPERATOR": "Opérateur test"}):
            reg.confirm_link(self.conn, self.link, "2026-01-01", "document", "")
        self.assertEqual(self._log()[-1][0], "Opérateur test")

    def test_second_confirmation_and_rejection_are_logged_and_history_kept(self):
        reg.confirm_link(self.conn, self.link, "2026-01-01", "document", "")
        reg.second_confirm(self.conn, self.link)
        other = reg.propose_link(self.conn, "ISO 22000:2018", "8.3", "r.pdf", "p. 1")
        reg.reject_link(self.conn, other, "hors sujet")
        actions = [r[1] for r in self._log()]
        self.assertEqual(actions, ["confirmer", "seconde confirmation", "rejeter"])

    def test_failed_second_confirmation_writes_no_audit_row(self):
        with self.assertRaises(ValueError):
            reg.second_confirm(self.conn, self.link)  # still only proposed
        self.assertEqual(self._log(), [])


if __name__ == "__main__":
    unittest.main()
