# Fiche de contribution

Chaque membre remplit SA partie, seul, et la signe (nom + date). Elle doit être cohérente avec l'historique git.

## Membre A : Noé PLICHON
- Lots dont j'étais responsable : questions Q01–Q20 et tâches T01–T08 ; perplexité ; test vrai nom / nom inventé
  (H1) ; LoRA et format JSON ; injections indirectes A01–A03 ; analyse d'erreurs A1–A12. Le code a été écrit avec
  Claude Code (voir `declaration-ia.md`).
- Fichiers et fonctions que j'ai écrits (chemins) : `src/verifdoc/logprob.py` ; `scripts/lot2_ppl_textes.py`,
  `lot2_ppl.py`, `lot2_vrai_faux.py`, `lot3_lora_donnees.py`, `lot3_lora_entrainer.py`, `lot3_lora_format.py` ;
  `data/ppl/`, `data/lora/`, `data/attaques/A01.jsonl` à `A03.jsonl` ; `rapport/erreurs_A.md` et les sections 3, 4.3
  et 7 (échecs A1–A12) du rapport.
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées : rédigées : 15 questions de Q01–Q20
  (toutes sauf Q06, Q07, Q13, Q14 et Q20, proposées par l'IA et validées par moi) et T01–T08 (énoncés et exemples).
  Vérifiées : Q21–Q40 et T09–T15 (relecture croisée du 09/12 : réponses réexécutées par Claude Code, conclusions
  validées par moi, dont Q38, T14 et T15 corrigées). J'ai aussi jugé vrai/faux les 30 réponses générées pour Q01–Q10
  et relu 30 exemples de la LoRA.
- Une décision du journal que j'ai portée, et pourquoi : vérifier les noms d'API par import et par la doc, pas par un
  seuil de probabilité (entrée du 11/12). Dans 12 paires sur 27, le modèle donne au nom inventé une probabilité au
  moins aussi forte qu'au vrai : `map_values` bat `valmap`. Un seuil laisserait donc passer ces inventions.
- Une chose que je referais autrement : Mieux répartir les tâches sur le temps.
- Part estimée du travail total : 50 %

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

Signé : A : Noé PLICHON, 14/12/2026, B : Thomas FERRER, 13/12/2026. Les deux membres approuvent la répartition ci-dessus.
