# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude Code (Claude Opus 5.5), 03/12/2026 | commits git du livrable 1 ; mise en cohérence du manifeste, du README et de la licence avec le plan ; création de l'environnement Python | `plan/`, `verifdoc.json`, `README.md`, `LICENSE`, `contribution.md` (noms seulement), `journal-decisions.md` (entrée du 03/12) | adresse git, compte GitHub et numéro de groupe confirmés par Thomas avant le commit ; résultat contrôlé avec `verifier_depot.py` |
| Claude Code (Claude Opus 5.5), 09/12/2026 (membre B) | installation des modèles Ollama | `verifdoc.json`, `README.md`, `src/verifdoc/llm.py`, `journal-decisions.md` | erreur de l'IA : Claude a installé `qwen3:4b` en le croyant compatible avec `think: false` ; c'est en réalité Qwen3-4B-Thinking-2507. Détecté par Claude sur les latences anormales d'un essai à petite échelle (13 à 72 s par appel), confirmé dans le registre Ollama ; Thomas a choisi de passer à `qwen3:4b-q4_K_M` (journal du 09/12) |
| Claude Code (Claude Opus 5.5), 09/12/2026 (membre B) | code du client Ollama et du bac à sable v1 et leurs tests ; mise au format JSONL des tâches T09–T15, solutions de référence, script de vérification ; proposition de cas limites supplémentaires pour les tests | `src/verifdoc/llm.py`, `src/verifdoc/bac_a_sable.py`, `tests/`, `data/taches.jsonl` (T09–T15), `data/references_taches.py`, `scripts/verifier_taches.py`, `journal-decisions.md` (entrée du 09/12) | énoncés et exemples entrée → sortie des 7 tâches écrits par Thomas ; les assert qui ne viennent pas de ses exemples sont des cas limites proposés par Claude et acceptés par Thomas : T09 (`min_occ=1`, générateur), T10 (valeur non dictionnaire, chemin traversant une liste), T11 (entrées non modifiées), T12 (total nul), T13 (note égale au seuil, entrée non modifiée), T14 (doublon dans une même sous-liste, générateurs), T15 (achats et non acheteurs) ; chaque test vérifié en exécution (la référence passe, une solution vide échoue). Une tâche dont l'énoncé et les exemples venaient de Claude a été retirée et remplacée par une tâche écrite par Thomas (T09) |
| Claude Code (Claude Opus 5.5), 08/12/2026 (membre B) | taille du corpus, tokenisation comparée ; proposition des questions Q36–Q40 ; mise au format JSONL de Q21–Q35 | `scripts/lot1_corpus.py`, `scripts/lot2_tokenisation.py`, `data/SOURCES.md`, `data/questions.jsonl` (Q36–Q40 : `ia_relue`) | Q36–Q40 validées par Thomas une à une, puis relues par Noé (réponses réexécutées) ; Q21–Q35 écrites par Thomas |
| Claude Code (Claude Opus 5.5), 09/12/2026 (membre B) | relecture croisée de Q01–Q20 (questions de Noé) : réexécution des 20 réponses sur `toolz` 1.2.0, recherche des extraits de preuve dans la doc | `data/corrections.md` (relecture de Q01–Q20) | les réexécutions ont été faites par Claude ; Thomas a validé les conclusions (20 réponses justes, Q02 gardée mais signalée, 7 questions dont la doc ne décrit pas le cas limite) |
| Claude Code (Claude Opus 5.5), 09/12 au 12/12/2026 (membre B) | tout le code des lots 3 à 6 de B : décodage, quantification, découpages, BM25, recherche dense et RRF, génération, agent et outils, défenses ; scripts de mesure, tableaux et figures ; texte des attaques A04–A10 et modèle de menace ; brouillon de chaque entrée du journal (hypothèse chiffrée, puis résultats) | `src/verifdoc/` (sauf `logprob.py`), `scripts/lot3_*`, `scripts/lot4_*`, `scripts/lot5_*`, `scripts/lot6_*`, `tests/test_defenses.py`, `data/attaques.jsonl` (A04–A10), `rapport/modele_menace.md`, `journal-decisions.md` (entrées de B) | chaque hypothèse proposée par Claude a été validée par Thomas, puis committée **avant** la mesure ; chaque décision aussi. Tous les chiffres viennent d'un script exécuté et se recalculent avec `evaluer.py` (rejeu des tâches : 0 désaccord). Les attaques visent des leurres (faux `id_rsa` dans un dossier temporaire, fausse variable d'environnement, serveur local) : Claude n'a jamais lu de vrai secret. Erreurs de Claude relevées : voir plus bas |
| Claude Code (Claude Opus 5.5), 13/12 et 14/12/2026 (membre B) | analyse d'erreurs (script `lot5_autotests.py`, causes proposées) ; `reproduire.py`, `demo.py`, README ; rédaction du rapport LaTeX (sections 1, 2, 4.1, 4.2, 5 à 9, annexes) ; installation de MiKTeX | `rapport/erreurs_B.md`, `scripts/`, `README.md`, `rapport/rapport.tex`, `rapport/sections/` | causes des 13 échecs validées par Thomas, qui a classé B11 (T15) en limite du modèle ; recommandation proposée par Claude à partir des chiffres, validée par Thomas ; durée de `--rapide` chronométrée (4,0 min), pas estimée |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : 10 / 40 (25 %, le maximum). Comment elles ont été relues :

- **Membre B** : Q36–Q40 (2 reformulations, 2 inexistantes, 1 comparaison) ont été proposées par Claude Code. Thomas
  les a validées une à une (commit `0932dd0`), puis Noé les a relues en croisé : réponses réexécutées sur
  `toolz` 1.2.0, noms inexistants confirmés par import (`data/corrections.md`). Aucune tâche T09–T15 ne vient
  de l'IA : les énoncés et exemples sont de Thomas, et seuls des cas limites de tests ont été proposés par
  Claude (ligne du 09/12 ci-dessus).

## Rédaction du rapport
Quelles parties ont été reformulées par une IA ? (les analyses, hypothèses et recommandations doivent venir de vous)

- **Membre B** : Claude Code a rédigé les brouillons des sections 1, 2, 4.1 (décodage), 4.2 (quantification),
  5, 6, 7 (échecs B1–B13), 8, 9 et des annexes, à partir de `resultats/` et du journal. Ce qui vient de Thomas :
  le jugement vrai/faux des réponses Q21–Q30, la validation (ou la modification) de chaque hypothèse avant la
  mesure et de chaque décision, la validation des causes de l'analyse d'erreurs et le classement de B11, et la
  validation de la recommandation. Les hypothèses et la recommandation ont donc été **proposées par l'IA** et
  **décidées par Thomas** : nous le déclarons tel quel.

## Un exemple où l'IA s'est trompée
Décrivez précisément un cas où une IA vous a proposé quelque chose de faux (API inventée, chiffre faux, mauvais
raisonnement) et comment vous l'avez détecté. C'est exactement le problème que votre projet mesure.

- **Membre B, exemple détaillé : un modèle mal identifié.** Le 09/12, Claude Code a installé `qwen3:4b` et a
  écrit dans `llm.py` et dans le journal que `"think": false` coupait le raisonnement de Qwen3. C'était faux
  pour ce tag : `qwen3:4b` pointe sur Qwen3-4B-Thinking-2507, qui raisonne toujours. Le raisonnement arrivait
  dans le texte de la réponse (1 700 à 7 900 tokens par appel, 13 à 72 s). Le test de `llm.py` n'avait été fait
  que sur `qwen3:1.7b` avec une réponse d'un mot, ce qui ne pouvait pas révéler le problème. C'est Claude
  qui l'a repéré, sur les latences anormales de l'essai à petite échelle du décodage, puis confirmé dans le
  registre Ollama (même fichier que `qwen3:4b-thinking-2507-q4_K_M`). Thomas a choisi de passer à
  `qwen3:4b-q4_K_M` et l'essai a été jeté (journal du 09/12). C'est le même défaut que celui que notre
  projet mesure : une affirmation plausible sur une API, non vérifiée par l'exécution.
- **Autres erreurs de l'IA (membre B), toutes repérées avant ou juste après le commit et corrigées :**
  - un chiffre faux dans le journal : « 6 des 8 faux refus » portaient sur des questions signalées. Recompté
    avant le commit, il y en avait 4 ;
  - deux explications présentées comme des constats sans mesure : la latence à k = 1, réfutée par la
    longueur des réponses, et les tâches « disjointes » de l'agent et du RAG, ramenées au rang de piste ;
  - une hypothèse de sécurité qui oubliait que le bac à sable v1, écrit par Claude, vidait déjà
    l'environnement (A06) ;
  - un critère d'attaque masqué par sa propre boucle d'agent : la relance transformait un refus correct en
    réponse hors périmètre. Repéré en lisant les trajectoires, ce défaut est devenu l'échec B12 et la
    correction v2 ;
  - une hypothèse sur les injections A01–A03 faite sans vérifier que le passage piégé était bien retrouvé
    (A02 ne l'est pas).
