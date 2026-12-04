"""Pages of the FSSC 22000 assistant (Streamlit, French interface).

Rules shown in the interface:
- A search hit is only a candidate. It becomes evidence after the user confirms it.
- A CAR is closed only with the status CLOS CONFIRMÉ.
- The source folder is read-only; only data\\fssc.db changes.
"""

import sqlite3
import sys
from contextlib import closing
from datetime import date
from pathlib import Path

import streamlit as st

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from fssc.core import audit  # noqa: E402
from fssc.documents import lifecycle as lc  # noqa: E402
from fssc.evidence import registry  # noqa: E402
from fssc.index import store  # noqa: E402

DB_PATH = PROJECT / "data" / "fssc.db"
SOURCE_ROOT = Path(r"D:\8-FSSC 22000 UOM 2026")
SOURCE_LABELS = {"document": "date écrite dans le document", "nom": "date dans le nom du fichier",
                 "modification": "date de modification (non confirmée)"}


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    store.init_db(conn)
    registry.init_schema(conn)
    from fssc.ai import budget
    budget.init_schema(conn)
    return conn


def _no_db() -> bool:
    if not DB_PATH.exists():
        st.error("Base de données absente : lancer d'abord l'indexation (python -m fssc.index index).")
        return True
    return False


def dashboard():
    st.title("Tableau de bord")
    if _no_db():
        return
    with closing(_connect()) as conn:
        docs = conn.execute("SELECT COUNT(*), SUM(passages) FROM documents").fetchone()
        clauses = len(registry.gap_clauses(conn)) - len(registry.chapter_clauses(conn))
        confirmed = conn.execute(
            "SELECT COUNT(DISTINCT referentiel || numero) FROM evidence_links WHERE statut='confirme'"
        ).fetchone()[0]
        findings = conn.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
        gaps = registry.gaps(conn, today=date.today())
    # Three columns per row so that the labels are not truncated on a laptop screen.
    c1, c2, c3 = st.columns(3)
    c1.metric("Documents indexés", docs[0] or 0)
    c2.metric("Passages recherchables", f"{(docs[1] or 0):,}".replace(",", " "))
    c3.metric("Exigences listées", clauses)
    c4, c5, c6 = st.columns(3)
    c4.metric("Avec preuve confirmée", confirmed)
    c5.metric("Sans preuve confirmée", len(gaps["sans_preuve"]))
    c6.metric("Preuves à renouveler", len(gaps["preuve_ancienne"]))
    c7, _ = st.columns(2)
    c7.metric("CAR non clôturées", f"{len(gaps['car_ouvertes'])} / {findings}")
    st.info("Les chiffres ci-dessus ne prouvent pas la conformité. Une exigence devient prouvée "
            "seulement après confirmation d'un lien par l'utilisateur.")


def search():
    st.title("Recherche dans les documents")
    if _no_db():
        return
    query = st.text_input("Mots ou expression", placeholder="ex. : revue de direction, FEFO, cadenas")
    limit = st.slider("Nombre maximal de résultats", 5, 100, 25)
    if not query.strip():
        st.caption("Tapez un mot pour rechercher. Chaque résultat indique le fichier et la page ou la feuille.")
        return
    with closing(_connect()) as conn:
        hits = store.search(conn, query, limit=limit)
    st.write(f"{len(hits)} résultat(s)")
    for h in hits:
        with st.container(border=True):
            st.markdown(f"**{h['rel_path']}** — {h['location']}")
            st.write(h["snippet"])
            st.code(str(SOURCE_ROOT / h["rel_path"]), language=None)


def matrix():
    st.title("Matrice exigences – preuves")
    if _no_db():
        return
    with closing(_connect()) as conn:
        rows = conn.execute(
            """SELECT c.referentiel, c.numero, c.titre,
                      SUM(CASE WHEN l.statut='confirme' THEN 1 ELSE 0 END),
                      SUM(CASE WHEN l.statut='propose' THEN 1 ELSE 0 END)
               FROM clauses c
               LEFT JOIN evidence_links l ON l.referentiel=c.referentiel AND l.numero=c.numero
               GROUP BY c.referentiel, c.numero, c.titre ORDER BY c.referentiel, c.rowid"""
        ).fetchall()
    with closing(_connect()) as conn:
        chapters = registry.chapter_clauses(conn)
    table = []
    for ref, num, titre, conf, prop in rows:
        if (ref, num) in chapters:
            continue
        if conf:
            etat = "Preuve confirmée"
        elif prop:
            etat = "Lien proposé, à confirmer"
        else:
            etat = "Aucune preuve"
        table.append({"référentiel": ref, "numéro": num, "titre": titre,
                      "liens confirmés": conf or 0, "liens proposés": prop or 0, "état": etat})
    st.dataframe(table, width="stretch", hide_index=True)
    st.caption("« Lien proposé » ne signifie pas preuve. Confirmez les liens dans la page Recherche "
               "ou ci-dessous.")
    st.subheader("Seconde confirmation (après relecture du document)")
    with closing(_connect()) as conn:
        pending = registry.pending_second_confirmation(conn)
    if not pending:
        st.caption("Aucune preuve confirmée n'attend une seconde confirmation.")
    else:
        st.dataframe([{"clause": p["numero"], "fichier": p["rel_path"], "lieu": p["location"],
                       "date écrite": p["date_preuve"]} for p in pending],
                     width="stretch", hide_index=True)
        second = st.selectbox("Preuve à reconfirmer", [p["id"] for p in pending],
                              format_func=lambda i: next(
                                  f"#{p['id']} · {p['numero']} · {p['rel_path']}"
                                  for p in pending if p["id"] == i))
        if st.button("Enregistrer la seconde confirmation"):
            with closing(_connect()) as conn:
                registry.second_confirm(conn, second)
            st.success("Seconde confirmation enregistrée.")
            st.rerun()
    st.subheader("Confirmer ou rejeter un lien proposé")
    with closing(_connect()) as conn:
        proposals = conn.execute(
            """SELECT id, referentiel, numero, rel_path, location FROM evidence_links
               WHERE statut='propose' ORDER BY id"""
        ).fetchall()
    if not proposals:
        st.caption("Aucun lien proposé en attente.")
        return
    labels = {p[0]: f"#{p[0]} · {p[1]} {p[2]} · {p[3]} ({p[4]})" for p in proposals}
    link_id = st.selectbox("Lien", list(labels), format_func=lambda i: labels[i])
    with st.form("confirm_link"):
        date_preuve = st.date_input("Date écrite dans le document", value=date.today())
        source = st.selectbox("Origine de la date", list(SOURCE_LABELS), format_func=SOURCE_LABELS.get)
        note = st.text_input("Note (facultatif)")
        c1, c2 = st.columns(2)
        ok = c1.form_submit_button("Confirmer le lien")
        ko = c2.form_submit_button("Rejeter le lien")
    if ok:
        with closing(_connect()) as conn:
            registry.confirm_link(conn, link_id, date_preuve.isoformat(), source, note)
        st.success("Lien confirmé.")
        st.rerun()
    if ko:
        with closing(_connect()) as conn:
            registry.reject_link(conn, link_id, note)
        st.warning("Lien rejeté.")
        st.rerun()


def car():
    st.title("Suivi des CAR 2024 et 2025")
    if _no_db():
        return
    with closing(_connect()) as conn:
        rows = conn.execute(
            """SELECT annee, clause, referentiel, constat, gravite, statut, remarque
               FROM findings ORDER BY annee, clause"""
        ).fetchall()
    if not rows:
        st.warning("Aucun CAR importé : lancer python -m fssc.evidence import-car.")
        return
    st.dataframe([
        {"année": a, "clause": c, "référentiel": r, "constat": k, "gravité": g,
         "statut": s, "remarque": m}
        for a, c, r, k, g, s, m in rows
    ], width="stretch", hide_index=True)
    st.caption("Seul le statut « CLOS CONFIRMÉ » compte comme clôture. Les autres statuts sont ouverts.")


def gaps():
    st.title("Lacunes")
    if _no_db():
        return
    with closing(_connect()) as conn:
        result = registry.gaps(conn, today=date.today())
    st.subheader(f"Exigences sans preuve confirmée ({len(result['sans_preuve'])})")
    st.dataframe(result["sans_preuve"], width="stretch", hide_index=True)
    st.subheader(f"Preuves à renouveler ({len(result['preuve_ancienne'])})")
    st.dataframe(result["preuve_ancienne"], width="stretch", hide_index=True)
    st.subheader(f"CAR non clôturées ({len(result['car_ouvertes'])})")
    st.dataframe(result["car_ouvertes"], width="stretch", hide_index=True)


SYSTEM_PROMPT = (
    "Tu réponds en français, à partir UNIQUEMENT des extraits fournis. "
    "Pour chaque affirmation, cite l'extrait par son numéro [1], [2]... "
    "Si les extraits ne suffisent pas, dis-le explicitement au lieu de répondre. "
    "Ne cite jamais une norme, une clause ou une page qui ne figure pas dans les extraits."
)


def assistant():
    from datetime import datetime
    from fssc.ai import budget, client, retrieval

    st.title("Assistant IA (phase 4)")
    if _no_db():
        return
    st.warning("Les réponses sont des propositions à vérifier. Elles ne prouvent pas la conformité.")
    question = st.text_area("Question", placeholder="ex. : Quelle est la preuve de la revue de direction 2025 ?")
    if not question.strip():
        st.caption("Les extraits trouvés dans les documents apparaîtront ici avant tout appel à l'IA.")
        return
    now = datetime.now()
    with closing(_connect()) as conn:
        excerpts = retrieval.retrieve(conn, question)
        spent = budget.spent_this_month(conn, now)
        est_in = budget.estimate_tokens(SYSTEM_PROMPT + question + "".join(e.text for e in excerpts))
        est_cost = budget.cost_usd(budget.DEFAULT_MODEL, est_in, 2000)
        allowed = budget.can_spend(conn, est_cost, now)
    st.subheader("Extraits trouvés (sources)")
    if not excerpts:
        st.info("Aucun extrait trouvé. Reformulez la question. Sans extrait, l'IA ne doit pas répondre.")
    for i, e in enumerate(excerpts, 1):
        with st.container(border=True):
            st.markdown(f"**[{i}]** {e.citation}")
            st.write(e.text)
    c1, c2, c3 = st.columns(3)
    c1.metric("Dépense du mois", f"{spent:.2f} $ / {budget.MONTHLY_CAP_USD:.0f} $")
    c2.metric("Coût estimé de cette question", f"{est_cost:.4f} $")
    key_ok = client.get_api_key() is not None
    c3.metric("Clé API", "configurée" if key_ok else "absente")
    if not key_ok:
        st.info("Aucune clé API. Définissez la variable ANTHROPIC_API_KEY, puis relancez l'application. "
                "Les extraits ci-dessus restent utilisables sans IA.")
    elif not allowed:
        st.error("Plafond mensuel atteint : l'appel est bloqué.")
    if st.button("Interroger l'IA", disabled=not (key_ok and allowed and excerpts)):
        context = "\n\n".join(f"[{i}] {e.citation}\n{e.text}" for i, e in enumerate(excerpts, 1))
        try:
            result = client.ask(budget.DEFAULT_MODEL, SYSTEM_PROMPT,
                                f"Extraits :\n{context}\n\nQuestion : {question}")
        except Exception as exc:  # network or API error: show it, do not hide it
            st.error(f"Échec de l'appel à l'API : {type(exc).__name__}")
            return
        with closing(_connect()) as conn:
            cost = budget.record(conn, budget.DEFAULT_MODEL, result["input_tokens"],
                                 result["output_tokens"], "question", datetime.now())
        st.markdown(result["text"])
        st.caption(f"Coût réel de cet appel : {cost:.4f} $ (tokens : {result['input_tokens']} entrée, "
                   f"{result['output_tokens']} sortie)")


_STATE_LABELS = {"OUVERTE": "ouverte, quiz non passé", "EN_COURS": "en cours, seuil théorique non atteint",
                 "TERMINEE": "terminée (connaissance théorique validée)"}
_PRACTICE_LABELS = {"VALIDEE": "validée", "NON_VALIDEE": "non validée", "NON_EVALUEE": "non évaluée"}


def _state_label(state: dict | None) -> str:
    return "non commencée" if state is None else _STATE_LABELS.get(state["statut"], state["statut"])


def _practice_label(state: dict | None) -> str:
    return "non évaluée" if state is None else _PRACTICE_LABELS.get(state["pratique"], "non évaluée")


def learning():
    from datetime import datetime
    from fssc.learning import competency, content, progress, providers

    st.title("Formation FSSC 22000")
    st.caption(content.DISCLAIMER)
    if _no_db():
        return
    labels = {lesson["id"]: f"Semaine {lesson['semaine']} — {lesson['titre']}" for lesson in content.LESSONS}
    lesson_id = st.selectbox("Leçon", list(labels), format_func=labels.get)
    lesson = next(item for item in content.LESSONS if item["id"] == lesson_id)
    marks = ",".join("?" * len(lesson["clauses"]))
    with closing(_connect()) as conn:
        progress.init_schema(conn)
        titles = sorted(conn.execute(
            f"SELECT DISTINCT numero, titre FROM clauses WHERE numero IN ({marks})",
            lesson["clauses"]).fetchall(),
            key=lambda t: [int(x) for x in t[0].split(".")])
        evidence = conn.execute(
            f"""SELECT numero, rel_path, location, date_preuve FROM evidence_links
                WHERE statut='confirme' AND numero IN ({marks}) ORDER BY numero, date_preuve DESC""",
            lesson["clauses"]).fetchall()
        competency.open_lesson(conn, lesson_id, datetime.now())  # opening is recorded; it never completes a lesson
        scores = progress.all_scores(conn)
        state = competency.lesson_states(conn).get(lesson_id)
    st.markdown(f"**État de la leçon :** {_state_label(state)}")

    st.subheader("Objectifs")
    for objective in lesson["objectifs"]:
        st.markdown(f"- {objective}")
    st.subheader("Clauses concernées")
    for numero, titre in titles:
        st.markdown(f"- **{numero}** — {titre}")
    st.subheader("Dans vos documents (preuves confirmées)")
    if evidence:
        st.dataframe([{"clause": n, "fichier": p, "lieu": l, "date écrite": d}
                      for n, p, l, d in evidence], width="stretch", hide_index=True)
    else:
        st.caption("Aucune preuve confirmée pour ces clauses. Voir la page Matrice.")

    st.subheader("Quiz")
    answers = {}
    for i, question in enumerate(lesson["questions"]):
        choice = st.radio(
            f"{i + 1}. {question['q']}", list(range(len(question["options"]))),
            format_func=lambda k, opts=question["options"]: opts[k],
            index=None, key=f"{lesson_id}-q{i}")
        if choice is not None:
            answers[i] = choice
    if st.button("Corriger le quiz"):
        points = progress.score(lesson["questions"], answers)
        total = len(lesson["questions"])
        if len(answers) < total:
            st.warning(f"Répondez aux {total} questions avant de corriger ({len(answers)} réponse(s)).")
        else:
            with closing(_connect()) as conn:
                validated = competency.record_quiz(conn, lesson_id, points, total, datetime.now())
            st.success(f"Score : {points} / {total}")
            if validated:
                st.success("Connaissance théorique validée : la leçon est terminée.")
            else:
                st.warning("Seuil non atteint (deux tiers de bonnes réponses requis). La leçon reste en cours.")
            for i, question in enumerate(lesson["questions"]):
                ok = answers.get(i) == question["bonne"]
                good = question["options"][question["bonne"]]
                st.markdown(f"{'✅' if ok else '❌'} **{i + 1}.** {question['explication']} "
                            f"(réponse : {good})")
    st.subheader("Formations externes sur FSSC 22000 v7")
    st.caption(providers.NOTE)
    for course in providers.COURSES:
        st.markdown(f"- **{course['fournisseur']}** — {course['formation']} · durée : {course['duree']} · "
                    f"[page de l'organisme]({course['url']})")
    st.subheader("Progression")
    with closing(_connect()) as conn:
        states = competency.lesson_states(conn)
        recs = dict(competency.recommendations(conn, competency.lesson_ids()))
    st.dataframe([{
        "leçon": labels[l["id"]],
        "état": _state_label(states.get(l["id"])),
        "connaissance théorique": "validée" if states.get(l["id"], {}).get("theorie") else "non validée",
        "compétence pratique": _practice_label(states.get(l["id"])),
        "meilleur score": f"{scores[l['id']][0]} / {scores[l['id']][1]}" if scores.get(l["id"], (0, 0))[1] else "—",
        "recommandation": recs[l["id"]],
    } for l in content.LESSONS], width="stretch", hide_index=True)

    st.subheader("Compétence pratique (évaluateur)")
    st.caption("Enregistrée au nom de l'évaluateur configuré (FSSC_OPERATOR). "
               "La formation ne contient pas encore de cas pratique publié : ce formulaire sert à consigner "
               "le résultat d'une évaluation faite par une personne.")
    operator = audit.operator()
    if operator == audit.NOT_CONFIGURED:
        st.warning("Évaluateur non configuré : définir FSSC_OPERATOR pour enregistrer une évaluation pratique.")
    p_score = st.number_input("Points obtenus", min_value=0, value=0, step=1, key=f"{lesson_id}-p-score")
    p_total = st.number_input("Points possibles", min_value=1, value=4, step=1, key=f"{lesson_id}-p-total")
    p_note = st.text_area("Observation de l'évaluateur", key=f"{lesson_id}-p-note")
    if st.button("Enregistrer l'évaluation pratique", disabled=operator == audit.NOT_CONFIGURED):
        if p_score > p_total:
            st.error("Les points obtenus ne peuvent pas dépasser les points possibles.")
        else:
            try:
                with closing(_connect()) as conn:
                    ok = competency.record_practical(conn, lesson_id, int(p_score), int(p_total),
                                                     p_note.strip(), datetime.now())
                st.success("Compétence pratique validée." if ok else "Compétence pratique non validée.")
            except ValueError as exc:
                st.error(str(exc))

    st.subheader("Historique des évaluations de cette leçon")
    with closing(_connect()) as conn:
        history_rows = competency.history(conn, lesson_id)
    if history_rows:
        st.dataframe([{
            "date": h["taken_at"], "type": "quiz" if h["kind"] == "QUIZ" else "pratique",
            "résultat": f"{h['score']} / {h['total']}", "validé": "oui" if h["passed"] else "non",
            "évaluateur": h["evaluator"], "observation": h["note"] or "",
        } for h in history_rows], width="stretch", hide_index=True)
    else:
        st.caption("Aucune évaluation enregistrée pour cette leçon.")


DOCUMENT_CATEGORIES = [
    "procédure", "instruction de travail", "étude HACCP", "PRP", "PRPo", "CCP",
    "spécification", "fiche", "formulaire", "enregistrement de suivi", "rapport d'audit",
    "non-conformité", "plan d'action", "preuve photographique", "autre",
]
DOCUMENT_STATUS_LABELS = {"DRAFT": "brouillon", "UNDER_REVIEW": "en revue",
                          "APPROVED": "approuvé", "OBSOLETE": "obsolète"}


def _run_action(action, success_text: str) -> None:
    """Run one lifecycle action and show its outcome; errors are shown, never raised."""
    try:
        result = action()
        st.success(success_text.format(result) if "{}" in success_text else success_text)
    except (lc.LifecycleError, sqlite3.Error) as exc:
        st.error(str(exc))


def documents():
    st.title("Gestion documentaire")
    st.caption("Le fichier d'origine n'est jamais modifié. Une proposition ne remplace jamais un document approuvé.")
    if _no_db():
        return
    operator = audit.operator()
    if operator == audit.NOT_CONFIGURED:
        st.warning("Opérateur non configuré : définir la variable FSSC_OPERATOR pour approuver ou accepter.")
    else:
        st.caption(f"Opérateur : {operator}")
    with closing(_connect()) as conn:
        managed = conn.execute(
            "SELECT rel_path, code, titre, categorie, service, proprietaire, statut FROM documents_managed ORDER BY code"
        ).fetchall()
        indexed = [r[0] for r in conn.execute("SELECT rel_path FROM documents ORDER BY rel_path")]
        clauses = conn.execute("SELECT referentiel, numero, titre FROM clauses ORDER BY referentiel, rowid").fetchall()

        st.subheader("Documents gérés")
        if managed:
            st.dataframe([
                {"Code": m[1], "Titre": m[2], "Catégorie": m[3], "Service": m[4],
                 "Propriétaire": m[5], "Statut": DOCUMENT_STATUS_LABELS.get(m[6], m[6])}
                for m in managed
            ], hide_index=True)
        else:
            st.info("Aucun document géré pour l'instant. Créez-en un ci-dessous à partir d'un fichier indexé.")

        st.subheader("Nouveau document géré")
        with st.form("create_document"):
            path = st.selectbox("Fichier indexé", indexed, index=None, placeholder="Choisir un fichier")
            code = st.text_input("Code (ex. PRO-HYG-01)")
            titre = st.text_input("Titre")
            categorie = st.selectbox("Catégorie", DOCUMENT_CATEGORIES)
            service = st.text_input("Service responsable")
            proprietaire = st.text_input("Propriétaire")
            submitted = st.form_submit_button("Créer le document géré")
        if submitted:
            if not path or not code.strip() or not titre.strip():
                st.error("Fichier, code et titre sont obligatoires.")
            else:
                _run_action(lambda: lc.create_document(conn, path, code.strip(), titre.strip(),
                                                       categorie, service.strip(), proprietaire.strip()),
                            "Document géré créé.")

        if not managed:
            return
        st.subheader("Cycle de vie")
        labels = {f"{m[1]} — {m[2]} ({DOCUMENT_STATUS_LABELS.get(m[6], m[6])})": m[0] for m in managed}
        choice = st.selectbox("Document", list(labels), key="lifecycle_doc")
        doc = labels[choice]
        status = next(m[6] for m in managed if m[0] == doc)
        c1, c2, c3, c4 = st.columns(4)
        if c1.button("Mettre en revue", disabled=status != "DRAFT"):
            _run_action(lambda: lc.set_status(conn, doc, "UNDER_REVIEW"), "Document mis en revue.")
        if c2.button("Renvoyer en brouillon", disabled=status != "UNDER_REVIEW"):
            _run_action(lambda: lc.set_status(conn, doc, "DRAFT"), "Document renvoyé en brouillon.")
        if c3.button("Approuver", disabled=status != "UNDER_REVIEW" or operator == audit.NOT_CONFIGURED):
            _run_action(lambda: lc.approve(conn, doc), "Document approuvé : version {} figée.")
        if c4.button("Rendre obsolète", disabled=status != "APPROVED"):
            _run_action(lambda: lc.set_status(conn, doc, "OBSOLETE"), "Document marqué obsolète.")

        st.subheader("Révisions")
        revisions = conn.execute(
            "SELECT version, kind, statut, created_at, author, summary, sha256 FROM document_revisions "
            "WHERE rel_path=? ORDER BY version", (doc,)
        ).fetchall()
        if revisions:
            st.dataframe([
                {"Version": r[0], "Type": "approuvée (figée)" if r[1] == "APPROVED" else "proposition",
                 "Statut": r[2], "Date": r[3], "Auteur": r[4], "Explication": r[5] or "",
                 "Empreinte SHA-256": (r[6] or "")[:16] + "…"}
                for r in revisions
            ], hide_index=True)
        else:
            st.info("Aucune révision pour ce document.")

        st.subheader("Proposer une révision (brouillon)")
        st.caption("Une proposition, qu'elle vienne d'une personne ou de l'IA, est enregistrée comme brouillon. "
                   "Le document et son fichier ne changent pas.")
        proposed = st.text_area("Texte proposé", key="proposed_text")
        explanation = st.text_area("Explication de chaque changement (obligatoire)", key="proposed_why")
        author = st.text_input("Auteur de la proposition", value="proposition manuelle", key="proposed_author")
        if st.button("Enregistrer la proposition"):
            if not proposed.strip() or not explanation.strip():
                st.error("Le texte proposé et son explication sont obligatoires.")
            else:
                _run_action(lambda: lc.propose_revision(conn, doc, proposed, explanation.strip(), author.strip()),
                            "Proposition enregistrée en brouillon (version {}).")

        st.subheader("Accepter une proposition")
        st.warning("Accepter une proposition ne modifie pas le fichier officiel : la mise à jour du fichier reste manuelle.")
        proposal_versions = [r[0] for r in revisions if r[1] == "PROPOSAL" and r[2] == "DRAFT"]
        if proposal_versions:
            version = st.selectbox("Proposition en brouillon", proposal_versions, key="accept_version")
            if st.button("Accepter cette proposition", disabled=operator == audit.NOT_CONFIGURED):
                _run_action(lambda: lc.approve_proposal(conn, doc, int(version)),
                            "Proposition acceptée. Mettez le fichier officiel à jour à la main.")
        else:
            st.info("Aucune proposition en brouillon pour ce document.")

        st.subheader("Exigences liées")
        link_labels = {f"{ref} · {num} — {tit}": (ref, num) for ref, num, tit in clauses}
        link_choice = st.selectbox("Exigence", list(link_labels), index=None,
                                   placeholder="Choisir une exigence", key="link_clause")
        if st.button("Lier à cette exigence", disabled=link_choice is None):
            ref, num = link_labels[link_choice]
            _run_action(lambda: lc.link_requirement(conn, doc, ref, num), "Lien enregistré.")
        links = conn.execute(
            "SELECT referentiel, numero, created_at FROM requirement_document_links WHERE rel_path=? "
            "ORDER BY referentiel, numero", (doc,)
        ).fetchall()
        if links:
            st.dataframe([{"Référentiel": r[0], "Exigence": r[1], "Date": r[2]} for r in links], hide_index=True)
        else:
            st.info("Aucune exigence liée à ce document.")


def settings():
    st.title("Paramètres")
    st.write(f"Base de données : `{DB_PATH}`")
    st.write(f"Dossier source (lecture seule) : `{SOURCE_ROOT}`")
    st.write("Seuil de fraîcheur des preuves : 365 jours (modifiable dans la ligne de commande "
             "avec `python -m fssc.evidence lacunes --max-age N`).")
    st.info("Assistant IA : la clé API se définit dans la variable d'environnement ANTHROPIC_API_KEY. "
            "Le plafond mensuel est de 10 $ (fssc/ai/budget.py). Aucun appel sans votre question.")
