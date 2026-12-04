"""Règles de réussite de la formation, en un seul endroit.

- Seuil théorique : deux tiers des réponses (2/3). Valeur validée par l'utilisateur le 2026-12-04.
  Ne pas la modifier sans nouvelle validation explicite de l'utilisateur.
- Les migrations anciennes (migration 4) gardent leur propre calcul : elles ne doivent pas changer
  si cette valeur change plus tard.
"""

THEORY_PASS_NUMERATOR = 2
THEORY_PASS_DENOMINATOR = 3
THRESHOLD_VALIDATED_BY = "utilisateur"
THRESHOLD_VALIDATED_ON = "2026-12-04"


def theory_passed(points: int, total: int) -> bool:
    return total > 0 and points * THEORY_PASS_DENOMINATOR >= total * THEORY_PASS_NUMERATOR
