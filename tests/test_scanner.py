import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fssc.inventory import scanner
from fssc.inventory.scanner import scan


def _make(root: Path, rel: str, content: bytes = b"x") -> Path:
    target = root / rel
    # Extended-length prefix so the helper itself can create paths over 260 characters.
    physical = "\\\\?\\" + str(target)
    os.makedirs(os.path.dirname(physical), exist_ok=True)
    with open(physical, "wb") as fh:
        fh.write(content)
    return target


class ScannerTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.mkdtemp()
        self.root = Path(self._tmp)

    def tearDown(self):
        # Long test paths need the extended-length prefix to be deleted on Windows.
        shutil.rmtree("\\\\?\\" + self._tmp, ignore_errors=True)

    def test_lists_all_files_with_fields(self):
        _make(self.root, "a.pdf")
        _make(self.root, "HACCP/b.docx")
        _make(self.root, "HACCP/sub/c.jfif")
        errors = []

        records = {r.name: r for r in scan(self.root, errors)}

        self.assertEqual(len(records), 3)
        self.assertEqual(errors, [])
        b = records["b.docx"]
        self.assertEqual(b.top_folder, "HACCP")
        self.assertEqual(b.depth, 1)
        self.assertEqual(b.handling, "extractable")
        a = records["a.pdf"]
        self.assertEqual(a.top_folder, "(racine)")
        self.assertEqual(a.depth, 0)

    def test_accented_and_long_paths(self):
        long_name = "Procédure d’hygiène " + "x" * 40
        rel = "/".join(["Procédure d’hygiène " + str(i) + "x" * 30 for i in range(6)])
        rel = rel + "/" + long_name + ".docx"
        _make(self.root, rel)
        errors = []

        records = list(scan(self.root, errors))

        self.assertEqual(errors, [])
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].name, long_name + ".docx")
        self.assertGreater(records[0].path_length, 260)

    def test_unreadable_dir_is_logged_and_scan_continues(self):
        _make(self.root, "ok/one.pdf")
        _make(self.root, "bloque/two.pdf")
        real_scandir = os.scandir

        def fake_scandir(path, *args, **kwargs):
            if str(path).endswith("bloque"):
                raise PermissionError(13, "Accès refusé", str(path))
            return real_scandir(path, *args, **kwargs)

        errors = []
        with mock.patch.object(scanner.os, "scandir", side_effect=fake_scandir):
            records = list(scan(self.root, errors))

        self.assertEqual([r.name for r in records], ["one.pdf"])
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].error_type, "PermissionError")
        self.assertTrue(errors[0].rel_path.endswith("bloque"))

    def test_scan_does_not_modify_source(self):
        _make(self.root, "a.pdf", b"abc")
        _make(self.root, "dir/b.docx", b"defgh")

        def snapshot():
            state = {}
            for dirpath, dirnames, filenames in os.walk(self.root):
                for name in dirnames + filenames:
                    p = os.path.join(dirpath, name)
                    st = os.stat(p)
                    state[p] = (st.st_size, st.st_mtime_ns)
            return state

        before = snapshot()
        list(scan(self.root, []))
        self.assertEqual(snapshot(), before)


if __name__ == "__main__":
    unittest.main()
