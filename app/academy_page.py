"""Page « Formation » : académie FSSC 22000 (phase C).

Onglets : Accueil, Parcours, Leçon, Compétences. Le contenu vient de fssc/learning/content.py,
la structure vient de la base (migration 5). Ouvrir une leçon ne la termine jamais.
"""

from contextlib import closing
from datetime import datetime

import streamlit as st

from fssc.core import audit
from fssc.learning import academy as ac
from fssc.learning import analysis as an
from fssc.learning import competency, content, providers, sections

_STATE_LABELS = {
    competency.OPEN: "ouverte, quiz non passé",
    competency.IN_PROGRESS: "en cours, seuil théorique non atteint",
    competency.DONE: "terminée (connaissance théorique validée)",
}
_PRACTICE_LABELS = {
    competency.PRACTICE_VALID: "validée",
    competency.PRACTICE_NOT_VALID: "non validée",
    competency.PRACTICE_NOT_ASSESSED: "non évaluée",
}
_LEVEL_LABELS = {"DEBUTANT": "débutant", "INTERMEDIAIRE": "intermédiaire", "AVANCE": "avancé",
                 "EXPERT": "expert"}
_LESSONS = {lesson["id"]: lesson for lesson in content.LESSONS}


def _state_label(state) -> str:
    return "non commencée" if state is None else _STATE_LABELS.get(state["statut"], state["statut"])


def _practice_label(state) -> str:
    return "non évaluée" if state is None else _PRACTICE_LABELS.get(state["pratique"], "non évaluée")


def _select_lesson(connect, lesson_id: str) -> None:
    """Button callback: select the lesson, remember the position and open it (never completes it)."""
    with closing(connect()) as conn:
        ac.open_lesson_at(conn, lesson_id, datetime.now())
    st.session_state["acad_lesson"] = lesson_id


def _lesson_meta(conn, lesson_id: str):
    return conn.execute(
        "SELECT l.titre, l.norme, l.edition, l.clauses, l.statut_verification, l.niveau, l.duree_min, "
        "m.titre, p.titre FROM learning_lessons l JOIN learning_modules m ON m.id = l.module_id "
        "JOIN learning_paths p ON p.id = m.path_id WHERE l.id = ?", (lesson_id,)).fetchone()


def _home(connect) -> None:
    with closing(connect()) as conn:
        all_ids = [le["id"] for le in ac.lessons_in_order(conn)]
        totals = ac.path_progress(conn, all_ids)
        resume = ac.resume_lesson(conn)
        recent = ac.recent_assessments(conn, limit=10)
        path_data = ac.paths(conn)
        recommended = next((p for p in path_data if p["lessons"] and
                            ac.path_progress(conn, p["lessons"])["terminees"] < len(p["lessons"])), None)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Terminées", totals["terminees"])
    c2.metric("En cours", totals["en_cours"])
    c3.metric("Ouvertes", totals["ouvertes"])
    c4.metric("Non commencées", totals["non_commencees"])
    st.caption("Ouvrir une leçon ne la termine pas. Une leçon est terminée seulement quand "
               "la connaissance théorique est validée.")

    st.subheader("Continuer")
    if resume:
        st.button(f"Reprendre : {_LESSONS.get(resume, {}).get('titre', resume)}",
                  on_click=_select_lesson, args=(connect, resume))
    else:
        st.caption("Aucune leçon ouverte pour l'instant.")

    st.subheader("Parcours recommandé")
    if recommended is None:
        st.caption("Aucun parcours avec des leçons disponibles.")
    else:
        st.markdown(f"**{recommended['titre']}**")

    st.subheader("Parcours")
    st.dataframe([{
        "parcours": p["titre"],
        "statut": {"A_CONSTRUIRE": "à construire", "EN_COURS": "en cours", "COMPLET": "complet"}[p["statut"]],
        "leçons": len(p["lessons"]),
    } for p in path_data], width="stretch", hide_index=True)

    st.subheader("Évaluations récentes")
    if recent:
        st.dataframe([{
            "date": r["taken_at"], "leçon": _LESSONS.get(r["lesson_id"], {}).get("titre", r["lesson_id"]),
            "type": "quiz" if r["kind"] == "QUIZ" else "pratique",
            "résultat": f"{r['score']} / {r['total']}", "validé": "oui" if r["passed"] else "non",
            "évaluateur": r["evaluator"],
        } for r in recent], width="stretch", hide_index=True)
    else:
        st.caption("Aucune évaluation enregistrée.")

    st.subheader("Formations externes sur FSSC 22000 v7")
    st.caption(providers.NOTE)
    for course in providers.COURSES:
        st.markdown(f"- **{course['fournisseur']}** — {course['formation']} · durée : {course['duree']} · "
                    f"[page de l'organisme]({course['url']})")


def _paths_view(connect) -> None:
    with closing(connect()) as conn:
        path_data = ac.paths(conn)
        states = competency.lesson_states(conn)
        meta = {lid: _lesson_meta(conn, lid) for lid in competency.lesson_ids()}
    if not path_data:
        st.info("Aucun parcours.")
        return
    labels = {p["id"]: p["titre"] for p in path_data}
    path_id = st.selectbox("Parcours", list(labels), format_func=labels.get, key="acad_path")
    path = next(p for p in path_data if p["id"] == path_id)
    if not path["lessons"]:
        st.info("Ce parcours est à construire : aucune leçon n'est publiée. "
                "Le contenu sera rédigé à partir de sources validées (voir docs/learning/SOURCES_RECOMMANDEES.md).")
        return
    with closing(connect()) as conn:
        counts = ac.path_progress(conn, path["lessons"])
    st.progress(counts["terminees"] / max(counts["total"], 1),
                text=f"{counts['terminees']} / {counts['total']} leçons terminées")
    for module in path["modules"]:
        if not module["lessons"]:
            continue
        st.subheader(module["titre"])
        for lesson_id in module["lessons"]:
            lesson = _LESSONS.get(lesson_id)
            if lesson is None:
                continue
            m = meta.get(lesson_id)
            cols = st.columns([5, 3, 2])
            cols[0].markdown(f"**{lesson['titre']}**  \n{'; '.join(lesson['objectifs'][:1])}")
            cols[1].caption(f"Statut : {_state_label(states.get(lesson_id))}  \n"
                            f"Niveau : {_LEVEL_LABELS.get(m[5], 'non défini') if m else 'non défini'}  \n"
                            f"Durée : {m[6] + ' min' if m and m[6] else 'non définie'}")
            cols[2].button("Ouvrir", key=f"open-{lesson_id}", on_click=_select_lesson,
                           args=(connect, lesson_id))


def _lesson_view(connect) -> None:
    lesson_id = st.session_state.get("acad_lesson")
    if not lesson_id or lesson_id not in _LESSONS:
        st.info("Choisissez une leçon dans l'onglet Parcours.")
        return
    lesson = _LESSONS[lesson_id]
    with closing(connect()) as conn:
        meta = _lesson_meta(conn, lesson_id)
        state = competency.lesson_states(conn).get(lesson_id)
        previous_id, next_id = ac.neighbours(conn, lesson_id)
        marks = ",".join("?" * len(lesson["clauses"]))
        titles = sorted(conn.execute(
            f"SELECT DISTINCT numero, titre FROM clauses WHERE numero IN ({marks})",
            lesson["clauses"]).fetchall(), key=lambda t: [int(x) for x in t[0].split(".")])
        evidence = conn.execute(
            f"""SELECT numero, rel_path, location, date_preuve FROM evidence_links
                WHERE statut='confirme' AND numero IN ({marks}) ORDER BY numero, date_preuve DESC""",
            lesson["clauses"]).fetchall()
    st.title(lesson["titre"])
    if meta:
        st.caption(f"Parcours : {meta[8]} · Module : {meta[7]}")
    st.markdown(f"**État :** {_state_label(state)} · **Compétence pratique :** {_practice_label(state)}")

    nav1, nav2 = st.columns(2)
    if previous_id:
        nav1.button(f"◀ {_LESSONS.get(previous_id, {}).get('titre', previous_id)}", key="prev",
                    on_click=_select_lesson, args=(connect, previous_id))
    if next_id:
        nav2.button(f"{_LESSONS.get(next_id, {}).get('titre', next_id)} ▶", key="next",
                    on_click=_select_lesson, args=(connect, next_id))

    st.subheader("Référence")
    if meta:
        st.markdown(f"- **Norme :** {meta[1] or 'non renseignée'}\n- **Édition :** {meta[2] or 'non renseignée'}\n"
                    f"- **Clauses :** {meta[3] or 'non renseignées'}\n"
                    f"- **Vérification du contenu :** {'en attente de revue' if meta[4] == 'EN_ATTENTE_REVUE' else meta[4]}")
    for numero, titre in titles:
        st.markdown(f"- **{numero}** — {titre}")

    st.subheader("Objectifs")
    for objective in lesson["objectifs"]:
        st.markdown(f"- {objective}")
    blocks = sections.sections_for(lesson_id)
    if blocks:
        st.caption("Chaque bloc indique sa nature. Une explication n'est pas le texte officiel de la norme.")
        for block in blocks:
            with st.container(border=True):
                st.markdown(f"**{sections.BLOCK_LABELS[block['type']]} — {block['titre']}**")
                st.markdown(block["texte"])
    else:
        st.info("Les sections détaillées de cette leçon ne sont pas encore rédigées : elles attendent des "
                "sources validées.")

    st.subheader("Dans vos documents (preuves confirmées)")
    if evidence:
        st.dataframe([{"clause": n, "fichier": p, "lieu": l, "date écrite": d}
                      for n, p, l, d in evidence], width="stretch", hide_index=True)
    else:
        st.caption("Aucune preuve confirmée pour ces clauses. Voir la page Matrice.")

    st.subheader("Quiz")
    questions = [ac.normalize_question(q) for q in lesson["questions"]]
    answered = 0
    for i, question in enumerate(questions):
        label = f"{i + 1}. {question['q']}"
        if question["type"] == "MULTIPLE":
            picked = st.multiselect(label, list(range(len(question["options"]))),
                                    format_func=lambda k, opts=question["options"]: opts[k],
                                    key=f"{lesson_id}-q{i}")
            answered += bool(picked)
        else:
            choice = st.radio(label, list(range(len(question["options"]))),
                              format_func=lambda k, opts=question["options"]: opts[k],
                              index=None, key=f"{lesson_id}-q{i}")
            answered += choice is not None
    st.progress(answered / max(len(questions), 1), text=f"{answered} / {len(questions)} réponses")
    if st.button("Corriger le quiz"):
        if answered < len(questions):
            st.warning(f"Répondez à toutes les questions avant de corriger ({answered} réponse(s)).")
        else:
            results = []
            for i, question in enumerate(questions):
                value = st.session_state.get(f"{lesson_id}-q{i}")
                if isinstance(value, list):
                    chosen = list(value)
                else:
                    chosen = [] if value is None else [value]
                results.append((i + 1, ac.grade(lesson["questions"][i], chosen), chosen))
            points = sum(1 for _, ok, _ in results if ok)
            with closing(connect()) as conn:
                validated = competency.record_quiz(conn, lesson_id, points, len(questions), datetime.now())
                ac.record_attempts(conn, lesson_id, results, datetime.now())
            st.session_state["acad_result"] = (lesson_id, points, len(questions), validated, results)

    stored = st.session_state.get("acad_result")
    if stored and stored[0] == lesson_id:
        _, points, total, validated, results = stored
        st.success(f"Score : {points} / {total}")
        if validated:
            st.success("Connaissance théorique validée : la leçon est terminée.")
        else:
            st.warning("Seuil non atteint (deux tiers de bonnes réponses requis). La leçon reste en cours.")
        for (position, ok, _), question in zip(results, questions):
            good = ", ".join(question["options"][k] for k in sorted(question["bonnes"]))
            st.markdown(f"{'✅' if ok else '❌'} **{position}.** {question['explication']} "
                        f"(réponse : {good})")
            if not ok:
                st.caption("À revoir : cette question correspond à une lacune à combler dans la leçon.")


def _competency_view(connect) -> None:
    lesson_id = st.session_state.get("acad_lesson")
    if not lesson_id or lesson_id not in _LESSONS:
        st.info("Choisissez une leçon dans l'onglet Parcours.")
        return
    lesson = _LESSONS[lesson_id]
    st.subheader(lesson["titre"])
    with closing(connect()) as conn:
        state = competency.lesson_states(conn).get(lesson_id)
        history = competency.history(conn, lesson_id)
    st.markdown(f"**Connaissance théorique :** {'validée' if state and state['theorie'] else 'non validée'}  \n"
                f"**Compétence pratique :** {_practice_label(state)}")
    st.caption("Ces deux compétences sont séparées. La compétence pratique n'est validée que par un "
               "évaluateur identifié (FSSC_OPERATOR).")

    st.subheader("Évaluation pratique")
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
                with closing(connect()) as conn:
                    ok = competency.record_practical(conn, lesson_id, int(p_score), int(p_total),
                                                     p_note.strip(), datetime.now())
                st.success("Compétence pratique validée." if ok else "Compétence pratique non validée.")
            except ValueError as exc:
                st.error(str(exc))

    st.subheader("Historique des évaluations de cette leçon")
    if history:
        st.dataframe([{
            "date": h["taken_at"], "type": "quiz" if h["kind"] == "QUIZ" else "pratique",
            "résultat": f"{h['score']} / {h['total']}", "validé": "oui" if h["passed"] else "non",
            "évaluateur": h["evaluator"], "observation": h["note"] or "",
        } for h in history], width="stretch", hide_index=True)
    else:
        st.caption("Aucune évaluation enregistrée pour cette leçon.")


def _gaps_view(connect) -> None:
    with closing(connect()) as conn:
        gaps = an.gap_lessons(conn)
        clauses = an.clauses_to_revise(conn)
        repeated = an.repeated_mistakes(conn)
        improved = an.progress_after_revision(conn)
        recs = an.recommendations(conn)
    st.subheader("Leçons à revoir")
    if not gaps:
        st.caption("Aucune lacune détectée à partir des évaluations enregistrées.")
    else:
        st.dataframe([{"leçon": _LESSONS.get(g, {}).get("titre", g),
                       "clauses": ", ".join(_LESSONS.get(g, {}).get("clauses", []))} for g in gaps],
                     width="stretch", hide_index=True)
        st.markdown(f"**Clauses à revoir :** {', '.join(clauses)}")
    st.subheader("Questions souvent manquées")
    if not repeated:
        st.caption("Aucune question manquée plusieurs fois.")
    else:
        st.dataframe([{"leçon": _LESSONS.get(r["lesson_id"], {}).get("titre", r["lesson_id"]),
                       "question": r["position"], "erreurs": f"{r['wrong']} / {r['total']}",
                       "rappel": r["explication"]} for r in repeated], width="stretch", hide_index=True)
    st.subheader("Progrès après révision")
    if not improved:
        st.caption("Aucune leçon n'a encore progressé entre deux évaluations.")
    else:
        st.dataframe([{"leçon": _LESSONS.get(i["lesson_id"], {}).get("titre", i["lesson_id"]),
                       "première": f"{i['first']['score']} / {i['first']['total']}",
                       "dernière": f"{i['last']['score']} / {i['last']['total']}",
                       "validée": "oui" if i["validated_now"] else "non"} for i in improved],
                     width="stretch", hide_index=True)
    st.subheader("Recommandations")
    st.dataframe([{"leçon": _LESSONS.get(r["lesson_id"], {}).get("titre", r["lesson_id"]),
                   "recommandation": r["message"]} for r in recs], width="stretch", hide_index=True)


def _statistics_view(connect) -> None:
    with closing(connect()) as conn:
        rate = an.success_rate(conn)
        subjects = an.subject_success(conn)
        days = an.progress_over_time(conn)
        development = an.competency_development(conn)
    c1, c2 = st.columns(2)
    c1.metric("Taux de réussite des quiz", "aucun quiz" if rate is None else f"{rate:.0%}")
    c2.metric("Modules évalués", len(subjects))
    st.subheader("Réussite par module (du plus faible au plus élevé)")
    if subjects:
        st.dataframe([{"module": s["module"], "réponses": s["total"],
                       "bonnes réponses": f"{s['correct']} / {s['total']}",
                       "taux": f"{s['rate']:.0%}"} for s in subjects], width="stretch", hide_index=True)
    else:
        st.caption("Aucune réponse enregistrée.")
    st.subheader("Évaluations par jour")
    if days:
        st.bar_chart({"évaluations": [d["evaluations"] for d in days],
                      "réussies": [d["reussies"] for d in days]}, x_label=None)
    else:
        st.caption("Aucune évaluation enregistrée.")
    st.subheader("Évolution des scores par leçon")
    if development:
        st.dataframe([{"leçon": _LESSONS.get(lid, {}).get("titre", lid),
                       "scores successifs": " → ".join(f"{s['score']}/{s['total']}" for s in scores)}
                      for lid, scores in development.items()], width="stretch", hide_index=True)
    else:
        st.caption("Aucun score de quiz.")


def render(connect, no_db) -> None:
    st.title("Académie FSSC 22000")
    st.caption(content.DISCLAIMER)
    if no_db():
        return
    home, path_tab, lesson_tab, competency_tab, gaps_tab, stats_tab = st.tabs(
        ["Accueil", "Parcours", "Leçon", "Compétences", "Lacunes", "Statistiques"])
    with home:
        _home(connect)
    with path_tab:
        _paths_view(connect)
    with lesson_tab:
        _lesson_view(connect)
    with competency_tab:
        _competency_view(connect)
    with gaps_tab:
        _gaps_view(connect)
    with stats_tab:
        _statistics_view(connect)
