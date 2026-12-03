# Phase 0–1: Environment & Inventory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up a Python environment on the target PC and produce a complete, read-only inventory of `D:\8-FSSC 22000 UOM 2026` (inventory.csv, summary.json, errors.csv), then stop for user approval.

**Architecture:** A small `fssc` package under `D:\FSSC_Assistant`. Phase 1 uses the Python standard library only (os.scandir, csv, json, unittest), so it works even if pip/PyPI is blocked. A command-line entry point `python -m fssc.inventory` walks the source tree iteratively, classifies each file by how later phases will handle it, and writes reports to `D:\FSSC_Assistant\reports\`. Nothing is ever written inside the source folder.

**Tech Stack:** Python 3.11+ (per-user install), standard library only, `unittest` for tests. Optional: PyMuPDF for Task 6 only.

**Spec:** `D:\FSSC_Assistant\docs\specs\2026-12-03-fssc-assistant-design.md`

## Global Constraints

- Source root: `D:\8-FSSC 22000 UOM 2026` — read-only. No write, rename, move, delete, or attribute change, ever.
- App root: `D:\FSSC_Assistant`. All outputs (reports, logs, venv) live here, on drive D (C: has only 6.2 GB free).
- Account is not admin: Python installs per-user only.
- Python 3.11+; Phase 1 code must import nothing outside the standard library (Task 6 excepted, and it must degrade gracefully).
- No file hashing in Phase 1 (duplicates are only *flagged* by name + size).
- CSV files: UTF-8 with BOM (`utf-8-sig`), delimiter `;` (French-locale Excel), so accents (é, è, ’) display correctly.
- User-facing report labels in French; code identifiers in English.
- No git on this PC: instead of commits, each task ends by appending a dated line to `PROJECT_STATUS.md`.
- STOP after Task 7 and wait for user approval before Phase 2.

## Review Focus

1. Paths longer than 260 characters and names with French accents/typographic apostrophes (`’`) — must be scanned and written to CSV intact (test in Task 3).
2. `--out` pointing inside the source folder — the CLI must refuse and exit non-zero without writing anything (test in Task 5).
3. A sub-folder that cannot be read (permission denied / vanished mid-scan) — logged to errors, scan continues (test in Task 3).
4. Office lock files (`~$xxx.docx`), `Thumbs.db`, `desktop.ini` — listed, flagged `temp_or_system`, not counted as documents (test in Task 2).
5. Zero-byte files and files with no extension — recorded with `extension=""` / `handling="unknown"`, flagged empty (tests in Tasks 2 and 4).

---

### Task 1: Python environment and project skeleton (Phase 0)

**Files:**
- Create: `D:\FSSC_Assistant\fssc\__init__.py` (`__version__ = "0.1.0"`)
- Create: `D:\FSSC_Assistant\fssc\inventory\__init__.py` (empty)
- Create: `D:\FSSC_Assistant\tests\__init__.py` (empty)
- Create: `D:\FSSC_Assistant\tests\test_smoke.py`
- Create: `D:\FSSC_Assistant\requirements.txt` (comment only: `# Phase 1: standard library only`)
- Create: `D:\FSSC_Assistant\.gitignore` (`.venv/`, `reports/`, `logs/`, `data/`, `__pycache__/`)
- Create: `D:\FSSC_Assistant\PROJECT_STATUS.md`, `D:\FSSC_Assistant\README.md` (stubs; filled in Task 5)

**Interfaces:**
- Produces: importable package `fssc`; venv at `D:\FSSC_Assistant\.venv`; test command `.\.venv\Scripts\python -m unittest discover -s tests -v` run from `D:\FSSC_Assistant`.

- [ ] **Step 1: Check whether Python and the network are reachable**
  Run: `py --version; python --version; Test-NetConnection pypi.org -Port 443`
  Expected now: no Python; network result recorded in PROJECT_STATUS.md.
- [ ] **Step 2: Install Python 3.12 for the current user**
  If network works: `winget install --id Python.Python.3.12 --scope user --silent --accept-package-agreements`.
  If not: ask the user to download the Windows installer (64-bit) from python.org in their own browser and run it with "Install for current user" + "Add python.exe to PATH" ticked. Do not attempt admin install.
  Verify: `py -3.12 --version` → `Python 3.12.x`.
- [ ] **Step 3: Create venv** — `py -3.12 -m venv D:\FSSC_Assistant\.venv`. Verify `D:\FSSC_Assistant\.venv\Scripts\python.exe --version`.
- [ ] **Step 4: Write `tests/test_smoke.py`**: `test_package_imports` asserts `fssc.__version__ == "0.1.0"`.
- [ ] **Step 5: Create the package files above, run tests** → `OK (1 test)`.
- [ ] **Step 6: Append to PROJECT_STATUS.md**: `2026-MM-DD — Phase 0 done: Python <ver>, venv, network <ok/blocked>`.

### Task 2: Handling classifier

**Files:**
- Create: `fssc/inventory/handling.py`
- Test: `tests/test_handling.py`

**Interfaces:**
- Produces: `classify_handling(name: str) -> str` returning one of `"extractable"`, `"needs_conversion"`, `"image"`, `"unsupported"`, `"temp_or_system"`, `"unknown"`; and `HANDLING_LABELS_FR: dict[str, str]` (French labels for reports).

Mapping (lower-cased extension):
- extractable: `.pdf .docx .xlsx .xlsm .pptx .vsdx .txt .csv`
- needs_conversion: `.doc .xls .msg .vsd .odt .ods .ppt .rtf`
- image: `.jpg .jpeg .jfif .png .gif .bmp .tif .tiff .heic`
- unsupported: `.mp4 .avi .mov .rar .zip .7z .exe`
- temp_or_system: name starts with `~$`, or name (case-insensitive) in `thumbs.db`, `desktop.ini`, `.ds_store` — checked before extension.
- anything else, including no extension: unknown.

- [ ] **Step 1: Write failing tests**
```python
def test_known_types(self):
    self.assertEqual(classify_handling("Plan HACCP.PDF"), "extractable")
    self.assertEqual(classify_handling("Procédure audit interne V2.doc"), "needs_conversion")
    self.assertEqual(classify_handling("photo.jfif"), "image")
    self.assertEqual(classify_handling("SGS 2025.rar"), "unsupported")
def test_temp_and_system(self):
    self.assertEqual(classify_handling("~$Plan daction.xlsx"), "temp_or_system")
    self.assertEqual(classify_handling("Thumbs.db"), "temp_or_system")
def test_unknown(self):
    self.assertEqual(classify_handling("LISEZMOI"), "unknown")
    self.assertEqual(classify_handling("fichier.xyz"), "unknown")
def test_every_category_has_french_label(self):
    for k in ["extractable","needs_conversion","image","unsupported","temp_or_system","unknown"]:
        self.assertIn(k, HANDLING_LABELS_FR)
```
- [ ] **Step 2: Run** `python -m unittest tests.test_handling -v` → FAIL (ImportError).
- [ ] **Step 3: Implement** in `fssc/inventory/handling.py` using `os.path.splitext(name)[1].lower()`.
- [ ] **Step 4: Run** → PASS (4 tests).
- [ ] **Step 5: Append line to PROJECT_STATUS.md.**

### Task 3: Read-only recursive scanner

**Files:**
- Create: `fssc/inventory/scanner.py`
- Test: `tests/test_scanner.py`

**Interfaces:**
- Consumes: `classify_handling(name)` from Task 2.
- Produces:
```python
@dataclass(frozen=True)
class FileRecord:
    rel_path: str        # relative to source root, backslashes
    name: str
    extension: str       # lower-case, with dot, "" if none
    size_bytes: int
    modified: str        # ISO 8601 local time, seconds precision
    top_folder: str      # first path component, "(racine)" for root files
    depth: int           # 0 for files directly in root
    path_length: int     # len of full absolute path
    handling: str

@dataclass(frozen=True)
class ScanError:
    rel_path: str
    error_type: str      # exception class name
    message: str

def scan(root: Path, errors: list[ScanError]) -> Iterator[FileRecord]
```
Approach: iterative stack of directories with `os.scandir`; use the `\\?\` extended-length prefix on the absolute root so long paths open; `follow_symlinks=False`; any `OSError` on a directory or `stat` appends a `ScanError` and continues. Only `scandir`/`stat` — never `open()` a file.

- [ ] **Step 1: Write failing tests** (build a tree in `tempfile.TemporaryDirectory`):
  - `test_lists_all_files_with_fields`: tree `a.pdf` (root), `HACCP\b.docx`, `HACCP\sub\c.jfif` → 3 records; `b.docx` has `top_folder == "HACCP"`, `depth == 1`, `handling == "extractable"`; root file has `top_folder == "(racine)"`, `depth == 0`.
  - `test_accented_and_long_paths`: a nested path whose full length > 260 with segment `Procédure d’hygiène` → record present, `name` equal to the original string, `path_length > 260`.
  - `test_unreadable_dir_is_logged_and_scan_continues`: patch `os.scandir` via `unittest.mock` to raise `PermissionError` for one sub-folder → one `ScanError(error_type="PermissionError")`, other files still returned.
  - `test_scan_does_not_modify_source`: snapshot `{path: (size, mtime_ns)}` of the tree before and after `list(scan(...))` → equal.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement `scan`.**
- [ ] **Step 4: Run** → PASS (4 tests).
- [ ] **Step 5: Append line to PROJECT_STATUS.md.**

### Task 4: Report writers

**Files:**
- Create: `fssc/inventory/reports.py`
- Test: `tests/test_reports.py`

**Interfaces:**
- Consumes: `FileRecord`, `ScanError` (Task 3); `HANDLING_LABELS_FR` (Task 2).
- Produces:
  - `write_inventory_csv(records: Iterable[FileRecord], path: Path) -> int` (returns row count). Columns, in order: `chemin_relatif;nom;extension;taille_octets;taille_mo;date_modification;dossier_principal;profondeur;longueur_chemin;traitement`. `taille_mo` rounded to 2 decimals with comma decimal separator.
  - `write_errors_csv(errors: Iterable[ScanError], path: Path) -> int`. Columns: `chemin_relatif;type_erreur;message`.
  - `build_summary(records: list[FileRecord], errors: list[ScanError], source_root: str, started: str, finished: str) -> dict` with keys:
    `source_root, scan_started, scan_finished, total_files, total_bytes, total_gb, by_extension{ext:{count,bytes}}, by_top_folder{folder:{count,bytes}}, by_handling{key:{label_fr,count,bytes}}, largest_files[20]{rel_path,size_bytes}, empty_files_count, long_paths_over_240_count, likely_duplicates{groups,files}, error_count`.
    `likely_duplicates`: groups of ≥2 records sharing (lower-cased name, size_bytes); `temp_or_system` and empty files excluded.
  - `write_summary_json(summary: dict, path: Path) -> None` (UTF-8, `ensure_ascii=False`, indent 2).

- [ ] **Step 1: Write failing tests**
  - `test_inventory_csv_roundtrip_accents`: write 2 records (one named `Procédure d’hygiène.docx`), read back with `encoding="utf-8-sig"`, `delimiter=";"` → header equals the column list above; name intact; file starts with BOM bytes `b"\xef\xbb\xbf"`.
  - `test_summary_counts`: 5 records (2 `.pdf` same name+size in different folders, 1 empty `.docx`, 1 `~$x.docx`, 1 `.mp4`) → `total_files == 5`, `by_extension[".pdf"]["count"] == 2`, `likely_duplicates == {"groups": 1, "files": 2}`, `empty_files_count == 1`, `by_handling["unsupported"]["count"] == 1`.
  - `test_largest_files_sorted_and_capped`: 25 records → `len(largest_files) == 20`, sizes descending.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS (3 tests).
- [ ] **Step 5: Append line to PROJECT_STATUS.md.**

### Task 5: Command-line entry point, safety guard, launcher, docs

**Files:**
- Create: `fssc/inventory/__main__.py`
- Create: `run_inventory.bat`
- Modify: `README.md`, `PROJECT_STATUS.md`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: `scan` (Task 3), all writers (Task 4).
- Produces: `main(argv: list[str] | None = None) -> int`; usage `python -m fssc.inventory --source <dir> --out <dir>`. Writes `inventory.csv`, `errors.csv`, `summary.json` into `--out\inventory_<YYYYMMDD_HHMMSS>\` (never overwrites a previous run) and a log to `D:\FSSC_Assistant\logs\inventory_<timestamp>.log` (stdlib `logging`, INFO). Prints a short French summary to the console. Exit codes: 0 ok, 2 bad arguments (source missing, or out inside source).

- [ ] **Step 1: Write failing tests**
  - `test_refuses_out_inside_source`: `main(["--source", src, "--out", src + "\\reports"])` → returns 2, and `src` contains no new entries.
  - `test_refuses_missing_source`: nonexistent source → returns 2.
  - `test_end_to_end_writes_three_reports`: small temp tree, out in another temp dir → returns 0; the single `inventory_*` sub-folder contains `inventory.csv`, `errors.csv`, `summary.json`; `summary["total_files"]` equals files created.
  Inside-check uses `Path.resolve()` and case-insensitive comparison (Windows).
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement `main` with `argparse`.**
- [ ] **Step 4: Run full suite** `python -m unittest discover -s tests -v` → all PASS.
- [ ] **Step 5: `run_inventory.bat`**: `cd /d D:\FSSC_Assistant` then `.venv\Scripts\python -m fssc.inventory --source "D:\8-FSSC 22000 UOM 2026" --out "D:\FSSC_Assistant\reports"` then `pause`.
- [ ] **Step 6: README.md** (French): purpose, install (Phase 0), how to run inventory, what each report contains, the read-only rule. **PROJECT_STATUS.md**: phase table (0–6) with status.

### Task 6: PDF text probe (optional — only if pip can install PyMuPDF)

**Files:**
- Create: `fssc/inventory/pdf_probe.py`
- Modify: `requirements.txt` (`pymupdf>=1.24`)
- Test: `tests/test_pdf_probe.py`

**Interfaces:**
- Consumes: `inventory.csv` from a Task 5 run.
- Produces: `probe_pdfs(source_root: Path, rel_paths: list[str]) -> list[dict]` → per file `{rel_path, pages, pages_without_text, status}` (`status` in `ok|encrypted|error`); a page is "without text" if `len(page.get_text().strip()) < 20`. CLI: `python -m fssc.inventory.pdf_probe --inventory <csv> --out <dir>` writes `pdf_text_probe.csv`. Default scope: PDFs under folders `2 docuemnt audite et reference FSSC22000`, `17-Rapport et plan daction  audit FSSC22000 -2025`, `25-plan audits +Rapport + plan daction+FDA` only. Opens each PDF read-only, one at a time, closes it immediately.

- [ ] **Step 0: Try** `.venv\Scripts\python -m pip install pymupdf`. If it fails (network), skip Task 6, note it in PROJECT_STATUS.md, move it to Phase 2.
- [ ] **Step 1: Failing tests**: generate a 2-page PDF with PyMuPDF in a temp dir (page 1 with text, page 2 blank) → `pages == 2`, `pages_without_text == 1`, `status == "ok"`; a non-PDF file renamed `.pdf` → `status == "error"`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Append line to PROJECT_STATUS.md.**

### Task 7: Real inventory run and results report — then STOP

- [ ] **Step 1: Confirm with the user** that the source path is `D:\8-FSSC 22000 UOM 2026` and the run may start.
- [ ] **Step 2: Run** `run_inventory.bat` (or the same command). Expected: ≈2,258 files, ≈4 GB, completes in minutes; peak memory well under 500 MB (check in Task Manager or log `tracemalloc` peak).
- [ ] **Step 3: If Task 6 is available**, run the PDF probe on the default scope.
- [ ] **Step 4: Report to the user (Arabic)**: totals; by type; by top folder; counts per handling category (how many need conversion, images, unsupported); likely duplicates; long paths; errors; share of key PDFs that look scanned; recommendation for Phase 2 (including whether Tesseract is needed and whether the `.rar` files should be extracted).
- [ ] **Step 5: Update PROJECT_STATUS.md** (Phase 1 done, report folder path). **STOP and wait for approval of Phase 2.**
