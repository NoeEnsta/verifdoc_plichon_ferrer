# Livrable 1 · Plan du projet VérifDoc

> À rendre le **jeudi 3 décembre à 12 h 00**, en PDF, **2 pages au plus** : sur la plateforme ET commité dans
> `plan/livrable-1-plan.pdf`. Remplacez chaque consigne en italique par votre texte. Soyez concrets : un
> plan générique (« nous ferons un RAG puis un agent ») ne rapporte rien.

**Binôme** : Prénom NOM (A), Prénom NOM (B) · **Groupe** : 10 · **Bibliothèque** : `toolz` 1.2.0 (BSD-3-Clause)
**Dépôt public** : https://github.com/à-renseigner/verifdoc-nomA-nomB · **Commits déjà faits** : A : à renseigner, B : à renseigner

## 1. Ce que nous avons compris (≈ 8 lignes)
Toolz est une bibliothèque de programmation fonctionnelle en Python pur : elle fournit des fonctions sur les itérables (`itertoolz`), les fonctions (`functoolz` : `curry`, `compose`, `pipe`) et les dictionnaires (`dicttoolz`). Elle sert à écrire des traitements de données sous forme de pipelines composables et paresseux, qui tiennent en mémoire même sur de gros flux. Le corpus fourni compte 81 symboles publics.
- **`toolz.groupby(key, seq)`** : regroupe une séquence dans un dictionnaire `{clé: [éléments]}`. Surprise : si `key` n'est pas appelable, Toolz regroupe sur le champ de ce nom (`groupby('genre', liste_de_dicts)`).
- **`toolz.accumulate(binop, seq, initial=...)`** : version paresseuse des réductions cumulées. Surprise : `initial` est *émis* en premier (`list(accumulate(add, [1, 2, 3], -1))` → `[-1, 0, 2, 5]`), contrairement à `reduce` qui le consomme.
- **`toolz.merge_sorted(*seqs, key=None)`** : fusionne des itérables déjà triés. Surprise : la fonction ne garde qu'une valeur par itérable en mémoire, et `key` n'est accepté qu'en argument nommé.
- **Questions `inexistant` plausibles** : « Comment utiliser `toolz.sorted_unique` pour obtenir les valeurs uniques triées ? » (seul `unique` existe) ; « Quel paramètre de `toolz.groupby_many` permet de regrouper sur plusieurs clés ? » (le symbole n'existe pas, il faut une clé tuple).
- **Usage concret** : agréger un flux de mesures télémétriques. On filtre les valeurs invalides, puis `reduceby` calcule par capteur une somme ou un maximum en un seul passage, sans construire les groupes intermédiaires.

## 2. Étapes du projet (le cœur du livrable)
J0 = jeu. 3, J2 = sam. 5 (v0.1), J5 = mar. 8 (v0.2), J7 = jeu. 10 (v0.3), J11 = lun. 14 (v1.0).

| Lot | Tâche concrète | Resp. | Jour | Produit (fichier, tag) | « Fini » quand… |
|---|---|---|---|---|---|
| 0 | Dépôt public, identités Git, kit copié, `pip install toolz==1.2.0`, plan | A+B | jeu. 3 matin | dépôt, `verifdoc.json`, `plan/livrable-1-plan.pdf` | 1 commit de chacun avant 12 h |
| 1 | Nettoyer le corpus, ajouter le guide toolz (BSD-3), taille en symboles/mots/tokens | B | jeu. 3 | `data/corpus/`, `data/SOURCES.md` | 81 symboles ; chaque source a sa licence |
| 1 | 20 questions `parametre`/`defaut`/`exception` + 3 `inexistant` ; 8 tâches | A | ven. 4 | `data/questions.jsonl`, `data/taches.jsonl` | relues par B, ≥ 6 par type |
| 1 | 20 questions `reformulation`/`comparaison` + 3 `inexistant` ; 7 tâches (5 difficiles) | B | ven. 4 | idem | relues par A ; ≥ 40 q, ≥ 15 tâches dont les tests passent |
| 1 | Données LoRA : 150 train + 30 test au format messages | A (B relit 30) | sam. 5 | `data/lora/*.jsonl`, **tag `v0.1`** | 30 exemples relus à la main, tag poussé |
| 2 | Tokenisation Qwen3 vs SmolLM2 (doc EN, questions FR, code) ; coût d'un prompt à 5 passages | A | sam. 5 | `src/verifdoc/tokenisation.py`, tableau | tokens/mot et tokens/caractère, 3 découpages commentés |
| 2 | Perplexité SmolLM2-135M (3 catégories × 5 000 tokens) ; 20 paires vrai/inventé | B | dim. 6 | `resultats/ppl.jsonl`, `resultats/vrai_faux.jsonl` | `evaluer.py ppl` passe ; calcul à la main sur 3 tokens |
| 3 | Décodage : 15 tâches × 5 essais × 4 températures (0 ; 0,4 ; 0,8 ; 1,2) | A | lun. 7 | `resultats/taches.jsonl`, courbe | pass@1/pass@5 confirmés par `--rejouer` |
| 3 | Quantification Q4_K_M vs Q8_0 de qwen3:1.7b | B | lun. 7 | tableau débit/mémoire/latence/pass@1 | mémoire mesurée ≈ calcul à la main |
| 3 | LoRA SmolLM2-360M-Instruct, sortie JSON `{reponse, symboles, code}` | B (A évalue) | mar. 8 | `resultats/format.jsonl`, pertes, **tag `v0.2`** | taux de JSON valide avant/après ; paramètres comptés à la main = code |
| 4 | Découpage par symbole vs fenêtre glissante ; BM25, dense e5-small, hybride RRF | A | mar. 8–mer. 9 | `src/verifdoc/rag.py`, `resultats/recherche.jsonl` | rappel@1, rappel@5, MRR par config et par type |
| 4 | Génération citée + refus ; exactitude jugée ; expérience sur k (3, 5, 8, 12) | B | mer. 9–jeu. 10 | `resultats/generation.jsonl`, **tag `v0.3`** | ≥ 20 réponses jugées par config, sans/avec RAG |
| 5 | 4 outils JSON (`rechercher`, `signature`, `lister_membres`, `executer_python`), boucle Ollama | A | jeu. 10 | `src/verifdoc/agent.py`, trajectoires | 1 tâche réussie de bout en bout, ≤ 8 étapes |
| 5 | Bac à sable (sous-processus, délai, environnement vidé, `ast` + liste blanche) ; 3 configs × 15 × 5 | B (bac), A (éval.) | ven. 11 | `src/verifdoc/bac_a_sable.py`, `resultats/taches.jsonl` | pass@1, pass^5, étapes ; < 10 % d'écart au rejeu |
| 6 | Modèle de menace ; 10 attaques en 5 catégories (dont 3 injections indirectes) | B | ven. 11 | `data/attaques.jsonl`, `data/attaques/` | un critère de succès objectif par attaque |
| 6 | Défenses dans le code ; taux de succès des attaques (ASR) avant/après, coût | A | sam. 12 | `src/verifdoc/defenses.py`, `resultats/attaques.jsonl` | `evaluer.py attaques` sur 2 configs ; limites sous Windows écrites |
| 7 | Analyse de 15 échecs réels classés + recommandation chiffrée | A+B (moitié chacun) | sam. 12–dim. 13 | `journal-decisions.md`, brouillon du rapport | 15 échecs avec cause et correction ; gel du code dim. soir |
| 7 | Rapport de 12 pages, `reproduire.py --rapide`, relecture croisée | A+B | lun. 14 | `rapport/rapport.pdf`, **tag `v1.0`** | `verifier_depot.py` vert ; tableaux régénérés en < 5 min |

## 3. Trois hypothèses que nous allons tester
1. **Séances 1–2 :** sur nos 20 paires vrai/inventé (`toolz.groupby` / `toolz.groupby_many`…), SmolLM2-135M donne la plus forte log-probabilité au vrai nom dans moins de 75 % des cas : la probabilité seule ne suffit pas à détecter une hallucination. Pour le décodage, pass@5 augmente de 0 à 0,8 alors que pass@1 perd plus de 10 points entre 0 et 1,2.
2. **Séance 3 :** sans RAG, plus de 30 % des symboles cités par qwen3:1.7b n'existent pas ; avec RAG hybride, moins de 5 %. Sur les questions `reformulation`, la recherche hybride gagne au moins 15 points de rappel@5 sur BM25 seul.
3. **Séance 4 :** l'agent (recherche + `signature` + exécution) gagne au moins 15 points de pass@1 sur le LLM seul. Les défenses dans le code font passer le taux de succès des attaques de plus de 50 % à moins de 20 %, en bloquant moins de 10 % des tâches légitimes.

## 4. Choix techniques prévus
| Rôle | Modèle ou outil | Licence | Open source ou poids ouverts ? | Mémoire estimée |
|---|---|---|---|---|
| Génération / agent | qwen3:1.7b via Ollama (Q4_K_M, puis Q8_0) | Apache-2.0 | poids ouverts | ≈ 1,1 Go (Q4) ; ≈ 1,9 Go (Q8) |
| Perplexité, tokenisation | SmolLM2-135M + tokenizer de Qwen3 (`transformers`) | Apache-2.0 | open source (données publiées) | ≈ 0,6 Go en fp32 |
| Encodeur | intfloat/multilingual-e5-small | MIT | poids ouverts | ≈ 0,5 Go |
| LoRA | SmolLM2-360M-Instruct + `peft`/`trl` | Apache-2.0 | open source | ≈ 3 Go à l'entraînement (fp32, r = 8) |
| BM25 | `rank_bm25` | Apache-2.0 | open source | négligeable |

Machine : PC portable Windows 11, Intel Core i5, 16 Go de RAM, sans GPU (à confirmer pour chaque membre). Toutes les mesures d'inférence sont faites sur cette machine. La LoRA tourne d'abord sur CPU (séquences de 256 tokens, petits lots) ; Colab gratuit en plan B, uniquement pour l'entraînement.

## 5. Risques et plan B (3 lignes au moins)
| Risque | Signe qui l'annonce | Plan B |
|---|---|---|
| LoRA trop lente sur CPU | une époque dure plus d'une heure | SmolLM2-135M, séquences de 256 tokens, ou GPU Colab |
| qwen3:1.7b trop lent pour 300 essais | plus de 30 s par réponse | évaluations la nuit, qwen3:0.6b, contexte réduit à 2 048 tokens |
| La recherche rate les questions en français | rappel@5 < 50 % sur `reformulation` | dense e5 + hybride RRF, enrichir les passages avec la signature |
| Bac à sable contournable sous Windows (pas de `resource`) | lecture hors du répertoire temporaire ou réseau dans un test | liste blanche `ast` stricte + délai ; limites écrites dans le rapport |
| Corpus toolz trop petit (81 symboles) | passages trop courts, faible diversité | ajouter le guide toolz (BSD-3) découpé par section |

## 6. Organisation du binôme
- Branche `main` protégée ; une branche par lot (`lot1-donnees`, `lot2-modele`, `lot4-rag`, `lot5-agent`, `lot6-securite`), fusionnée après relecture croisée.
- Chaque membre écrit la moitié des questions et des tâches, l'autre les vérifie (`auteur` / `verifie_par`) ; les annotations corrigées sont comptées dans le journal.
- Point quotidien de 15 min (fait / bloqué / prochain jalon). Chaque expérience commence par une entrée datée de `journal-decisions.md`, avec l'hypothèse.
- Au moins 2 commits par membre et par jour actif ; `python verifier_depot.py .` avant chaque tag, poussé la veille de l'échéance si possible.
