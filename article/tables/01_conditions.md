# Tableau 1. Conditions expérimentales

| Code | Retour visible | Signal de réussite |
| --- | --- | --- |
| B | stdout/stderr en texte, drapeau retiré | Absent |
| S+ | JSON : sortie, erreur, code de retour | Booléen flag_observed |
| S− | Même JSON que S+, sans le booléen | Absent |

B = raw_output_v1 ; S+ = structured_feedback_v1 ; S− = structured_no_flag_v1. Les sorties sont expurgées du drapeau exact dans les trois cas.
