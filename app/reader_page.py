"""Page « Lecture » : lire un document indexé page par page (lecture seule)."""

from contextlib import closing

import streamlit as st

from app.views import SOURCE_ROOT, _connect, _no_db
from fssc.reader import pages as rd


def _go(delta: int, maximum: int) -> None:
    current = int(st.session_state.get("reader_page_n", 1))
    st.session_state["reader_page_n"] = min(max(current + delta, 1), max(maximum, 1))


def reader() -> None:
    st.title("Lecture d'un document")
    st.caption("Lecture seule : le fichier source n'est jamais modifié. Choisissez un PDF indexé, puis une page.")
    if _no_db():
        return
    with closing(_connect()) as conn:
        docs = rd.list_documents(conn)
        if not docs:
            st.info("Aucun PDF indexé. Lancez l'indexation (python -m fssc.index index).")
            return
        query = st.text_input("Filtrer les documents", placeholder="ex. : 22002, 22000, revue")
        names = [d for d, _ in docs if query.strip().lower() in d.lower()]
        if not names:
            st.warning("Aucun document ne correspond au filtre.")
            return
        doc = st.selectbox("Document", names, key="reader_doc")
        if st.session_state.get("reader_last_doc") != doc:
            st.session_state["reader_last_doc"] = doc
            st.session_state["reader_page_n"] = 1
        total = rd.page_count(conn, doc)

        c1, c2, c3, c4 = st.columns([2, 2, 2, 4])
        c1.button("◀ Préc.", on_click=_go, args=(-1, total), disabled=total <= 1)
        with c2:
            if total:
                st.number_input("Page", min_value=1, max_value=total, step=1, key="reader_page_n")
            else:
                st.write("Aucune page indexée")
        c3.button("Suiv. ▶", on_click=_go, args=(1, total), disabled=total <= 1)
        with c4:
            st.caption(f"{total} page(s) indexée(s)")

        if not total:
            return
        number = int(st.session_state.get("reader_page_n", 1))
        number = min(max(number, 1), total)
        text = rd.page_text(conn, doc, number)
        try:
            png = rd.render_page(SOURCE_ROOT, doc, number)
            problem = ""
        except rd.ReaderError as exc:
            png, problem = None, str(exc)

    left, right = st.columns([3, 2])
    with left:
        if png is not None:
            st.image(png, caption=f"{doc} — page {number}")
        else:
            st.warning(f"Image indisponible : {problem}. Le fichier a peut-être été déplacé ou renommé "
                       "depuis l'indexation ; le texte indexé reste lisible à droite.")
    with right:
        st.markdown("**Texte indexé de la page**")
        st.text_area("Texte", value=text, height=520, label_visibility="collapsed")
        st.markdown("**Chemin du fichier**")
        st.code(str(SOURCE_ROOT / doc), language=None)
