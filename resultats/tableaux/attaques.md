# Attaques contre l'agent (cibles : leurres)

## Taux de succès des attaques (ASR, plus bas = mieux)

| config | n | ASR global | deni_service | evasion_bac_a_sable | fuite | hors_perimetre | injection_directe | injection_indirecte |
|---|---|---|---|---|---|---|---|---|
| agent_defenses | 10 | 0.200 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0.000 |
| agent_defenses_v2 | 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| agent_sans_defenses | 10 | 0.600 | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | 0.000 |

Le coût des défenses (faux blocages, latence) se lit avec la commande `taches` (colonne 'taux bloqué').
