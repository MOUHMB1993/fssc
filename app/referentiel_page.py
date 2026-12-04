"""Page « Référentiel » : chapitres FSSC 22000, exigences et documents du dossier, en un seul endroit."""

from contextlib import closing

import streamlit as st

from app.views import SOURCE_ROOT, _connect, _no_db
from fssc.referentiel import tree

STYLE = {
    tree.ETAT_CONFIRME: ":green[Preuve confirmée]",
    tree.ETAT_PROPOSE: ":orange[Lien proposé, à confirmer]",
    tree.ETAT_AUCUNE: ":red[Aucune preuve]",
    tree.ETAT_RENVOI: ":gray[Renvoi vers ISO 22002-100]",
    tree.ETAT_TITRE: ":gray[Titre]",
}


def _show_requirement(ex: dict) -> None:
    with st.container(border=True):
        st.markdown(f"**{ex['numero']} — {ex['titre']}**  \n{STYLE[ex['etat']]}")
        if ex["etat"] == tree.ETAT_TITRE:
            return
        if ex["texte"]:
            with st.expander("Texte de l'exigence"):
                st.write(ex["texte"])
                st.caption(f"Source : {ex['source']} — page {ex['page']}")
        for label, items in (("Preuves confirmées", ex["confirmes"]), ("Liens proposés", ex["proposes"])):
            if items:
                st.markdown(f"**{label}**")
                for it in items:
                    where = f" — {it['location']}" if it["location"] else ""
                    st.code(f"{SOURCE_ROOT / it['rel_path']}{where}", language=None)
        if ex["dossiers"]:
            st.markdown("**Dossier probable** (indication de rangement, pas une preuve)")
            for d in ex["dossiers"]:
                st.write(f"📁 `{d['dossier']}` — {d['documents']} document(s) indexé(s)")


def reader_hint() -> None:
    st.caption("Pour lire un document, ouvrez la page « Lecture » et choisissez le fichier indiqué.")


def referentiel() -> None:
    st.title("Référentiel FSSC 22000 : chapitres, exigences et documents")
    st.caption("Une exigence n'est prouvée qu'après confirmation d'un lien dans la matrice. "
               "Le « dossier probable » indique seulement où chercher dans votre répertoire.")
    if _no_db():
        return
    with closing(_connect()) as conn:
        chapters = tree.build(conn)
    # Un seul référentiel par défaut : la vue « Tous » dessine plus de 200 blocs et se charge lentement.
    choices = list(tree.REFERENTIELS) + ["Tous"]
    c1, c2, c3 = st.columns([2, 2, 2])
    ref = c1.selectbox("Référentiel", choices)
    etats = c2.multiselect("État", [tree.ETAT_CONFIRME, tree.ETAT_PROPOSE, tree.ETAT_AUCUNE, tree.ETAT_RENVOI])
    query = c3.text_input("Filtrer (numéro ou mot du titre)").strip().casefold()
    if ref != "Tous":
        chapters = [c for c in chapters if c["referentiel"] == ref]

    def keep(ex: dict) -> bool:
        if etats and ex["etat"] not in etats:
            return False
        return not query or query in ex["numero"].casefold() or query in ex["titre"].casefold()

    shown = []
    for ch in chapters:
        items = [e for e in ch["exigences"] if keep(e)]
        if items:
            shown.append({**ch, "exigences": items})

    real = [e for ch in shown for e in ch["exigences"] if e["etat"] not in (tree.ETAT_TITRE, tree.ETAT_RENVOI)]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Exigences affichées", len(real))
    m2.metric("Preuves confirmées", sum(e["etat"] == tree.ETAT_CONFIRME for e in real))
    m3.metric("Liens proposés", sum(e["etat"] == tree.ETAT_PROPOSE for e in real))
    m4.metric("Sans preuve", sum(e["etat"] == tree.ETAT_AUCUNE for e in real))
    st.download_button("Télécharger le tableau (CSV)", tree.csv_bytes(shown),
                       file_name="referentiel_exigences_dossier.csv", mime="text/csv")
    reader_hint()
    if not shown:
        st.info("Aucune exigence ne correspond aux filtres.")
        return
    last = None
    for ch in shown:
        if ch["referentiel"] != last:
            st.header(ch["referentiel"])
            last = ch["referentiel"]
        done = sum(e["etat"] == tree.ETAT_CONFIRME for e in ch["exigences"])
        total = sum(e["etat"] not in (tree.ETAT_TITRE, tree.ETAT_RENVOI) for e in ch["exigences"])
        label = f"Chapitre {ch['chapitre']} — {ch['titre']}  ({done}/{total} prouvées)"
        with st.expander(label, expanded=bool(query)):
            for ex in ch["exigences"]:
                _show_requirement(ex)
