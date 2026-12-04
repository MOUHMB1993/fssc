"""Entry point: streamlit run app/main.py (or run.bat)."""

import sys
from pathlib import Path

import streamlit as st

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from app import reader_page, referentiel_page, views  # noqa: E402

st.set_page_config(page_title="FSSC 22000 — Assistant audit", layout="wide")

# Indicator labels wrap onto several lines instead of being cut with an ellipsis (dashboard, narrow screens).
st.markdown(
    "<style>"
    "[data-testid='stMetricLabel'] p, [data-testid='stMetricLabel'] label "
    "{white-space: normal !important; overflow: visible !important; text-overflow: clip !important;}"
    "</style>",
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner=False)
def _startup_once() -> dict:
    """Daily backup and pending migrations, run once per server process (not on each rerun).
    Never restores anything automatically."""
    from fssc.core import startup
    return startup.run_startup()


_startup_result = _startup_once()
if _startup_result.get("error"):
    st.error(f"Démarrage : {_startup_result['error']} Consultez logs/backup.log.")

pages = [
    st.Page(views.dashboard, title="Tableau de bord", default=True),
    st.Page(referentiel_page.referentiel, title="Référentiel"),
    st.Page(views.search, title="Recherche"),
    st.Page(views.matrix, title="Matrice exigences–preuves"),
    st.Page(reader_page.reader, title="Lecture"),
    st.Page(views.documents, title="Gestion documentaire"),
    st.Page(views.car, title="Suivi CAR"),
    st.Page(views.gaps, title="Lacunes"),
    st.Page(views.learning, title="Formation"),
    st.Page(views.assistant, title="Assistant IA"),
    st.Page(views.settings, title="Paramètres"),
]
st.navigation(pages).run()
