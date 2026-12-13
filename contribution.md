# Fiche de contribution

Chaque membre remplit SA partie, seul, et la signe (nom + date). Elle doit être cohérente avec l'historique git.

## Membre A : Noé PLICHON
- Lots dont j'étais responsable :
- Fichiers et fonctions que j'ai écrits (chemins) :
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées :
- Une décision du journal que j'ai portée, et pourquoi :
- Une chose que je referais autrement :
- Part estimée du travail total : .. %

## Membre B : Thomas FERRER
- Lots dont j'étais responsable : corpus et sa taille ; tokenisation ; client Ollama et bac à sable ;
  décodage ; quantification ; RAG (découpages, recherche, génération, nombre de passages k) ; agent ; sécurité
  (modèle de menace, attaques A04–A10, défenses, mesure de A01–A03) ; reproduction, README et assemblage du
  rapport. Le code a été écrit avec Claude Code (voir `declaration-ia.md`).
- Fichiers et fonctions que j'ai écrits (chemins) : `src/verifdoc/llm.py`, `bac_a_sable.py`, `corpus.py`,
  `recherche.py`, `generation.py`, `outils.py`, `agent.py`, `defenses.py` ; `scripts/lot1_corpus.py`,
  `lot2_tokenisation.py`, `lot3_decodage.py`, `lot3_figure_decodage.py`, `lot3_quantif.py`, `lot4_*.py`,
  `lot5_*.py`, `lot6_*.py`, `verifier_taches.py`, `reproduire.py`, `demo.py` ; `tests/test_llm.py`,
  `test_bac_a_sable.py`, `test_defenses.py` ; `rapport/modele_menace.md`, `rapport/erreurs_B.md`,
  `rapport/rapport.tex` et les sections 1, 2, 4.1, 4.2, 5 à 9 et les annexes.
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées : rédigées : Q21–Q35 et T09–T15
  (énoncés et exemples) ; Q36–Q40 proposées par l'IA et validées par moi. Vérifiées : Q01–Q20 (relecture
  croisée du 09/12 : les réponses ont été réexécutées par Claude Code, j'ai validé les conclusions, dont Q02
  signalée). J'ai aussi jugé vrai/faux les 30 réponses générées pour Q21–Q30.
- Une décision du journal que j'ai portée, et pourquoi : corriger la boucle de l'agent (`agent_defenses_v2`)
  plutôt que d'ajouter des règles au prompt. Les attaques ont montré que notre propre relance transformait un
  refus correct en réponse hors périmètre (A10). La correction ramène l'ASR de 2/10 à 0/10, pour un essai réussi
  de moins sur 75 (pass@1 0,293 → 0,280).
- Une chose que je referais autrement : commencer plus tôt. Trois jours sans avancée (replanification du
  08/12) nous ont fait manquer le tag `v0.3` et ont concentré toutes les mesures sur quatre jours ; avec plus de
  temps, chaque attaque aurait été jouée plusieurs fois.
- Part estimée du travail total : 50 %

Signé : A (date), B : Thomas FERRER, 13/12/2026. Les deux membres approuvent la répartition ci-dessus.
