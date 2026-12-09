# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude Code (Claude Opus 5.5), 03/12/2026 | commits git du livrable 1 ; mise en cohérence du manifeste, du README et de la licence avec le plan ; création de l'environnement Python | `plan/`, `verifdoc.json`, `README.md`, `LICENSE`, `contribution.md` (noms seulement), `journal-decisions.md` (entrée du 03/12) | adresse git, compte GitHub et numéro de groupe confirmés par Thomas avant le commit ; résultat contrôlé avec `verifier_depot.py` |
| Claude Code (Claude Opus 5.5), 09/12/2026 (membre B) | installation des modèles Ollama | `verifdoc.json`, `README.md`, `src/verifdoc/llm.py`, `journal-decisions.md` | erreur de l'IA : Claude a installé `qwen3:4b` en le croyant compatible avec `think: false` ; c'est en réalité Qwen3-4B-Thinking-2507. Détecté par Claude sur les latences anormales d'un essai à petite échelle (13 à 72 s par appel), confirmé dans le registre Ollama ; Thomas a choisi de passer à `qwen3:4b-q4_K_M` (journal du 09/12) |
| Claude Code (Claude Opus 5.5), 09/12/2026 (membre B) | code du client Ollama et du bac à sable v1 et leurs tests ; mise au format JSONL des tâches T09–T15, solutions de référence, script de vérification ; proposition de cas limites supplémentaires pour les tests | `src/verifdoc/llm.py`, `src/verifdoc/bac_a_sable.py`, `tests/`, `data/taches.jsonl` (T09–T15), `data/references_taches.py`, `scripts/verifier_taches.py`, `journal-decisions.md` (entrée du 09/12) | énoncés et exemples entrée → sortie des 7 tâches écrits par Thomas ; les assert qui ne viennent pas de ses exemples sont des cas limites proposés par Claude et acceptés par Thomas : T09 (`min_occ=1`, générateur), T10 (valeur non dictionnaire, chemin traversant une liste), T11 (entrées non modifiées), T12 (total nul), T13 (note égale au seuil, entrée non modifiée), T14 (doublon dans une même sous-liste, générateurs), T15 (achats et non acheteurs) ; chaque test vérifié en exécution (la référence passe, une solution vide échoue). Une tâche dont l'énoncé et les exemples venaient de Claude a été retirée et remplacée par une tâche écrite par Thomas (T09) |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : .. / .. (25 % au maximum). Comment elles ont été relues :

## Rédaction du rapport
Quelles parties ont été reformulées par une IA ? (les analyses, hypothèses et recommandations doivent venir de vous)

## Un exemple où l'IA s'est trompée
Décrivez précisément un cas où une IA vous a proposé quelque chose de faux (API inventée, chiffre faux, mauvais
raisonnement) et comment vous l'avez détecté. C'est exactement le problème que votre projet mesure.
