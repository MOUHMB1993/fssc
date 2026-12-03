"""Script de test : affiche la page « Gestion documentaire » seule (utilisé par test_documents_page)."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from app import views  # noqa: E402

views.documents()
