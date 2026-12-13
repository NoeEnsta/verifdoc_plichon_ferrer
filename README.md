# VérifDoc : assistant de documentation pour `toolz`

> Binôme : Noé PLICHON, Thomas FERRER · Groupe n° 5 · Cours « Grands modèles de langage », 2026

VérifDoc répond en français sur la bibliothèque Python `toolz` 1.2.0 avec un modèle local (Qwen3-4B via Ollama).
Il cite les passages de la documentation qu'il utilise, refuse quand la documentation ne permet pas de répondre,
et fait écrire puis tester du code par un agent. Sur nos 15 tâches de code, l'agent réussit **38,7 %** des essais
(pass@1) contre 14,7 % pour le modèle seul. Avec les défenses (v2), aucune de nos 10 attaques ne réussit,
pour un pass@1 de 28,0 % (`resultats/tableaux/evaluer_taches.md`, `resultats/tableaux/attaques.md`).

## Matériel utilisé
PC portable, GPU NVIDIA RTX 4080 Laptop (12 Go de VRAM), 32 Go de RAM, Windows 11. Les chiffres du rapport ont été obtenus sur cette machine, sauf la perplexité, le test vrai / inventé et la LoRA, mesurés sur un second PC portable (NVIDIA RTX 4060 Laptop, 8 Go de VRAM, Windows 11).

## Installation
```bash
# Python 3.11 ou plus (exigé par transformers 5.27.0)
python -m venv .venv && .venv\Scripts\activate      # Windows  (Linux/macOS : source .venv/bin/activate)
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130   # GPU NVIDIA ; sans cette ligne, pip installe la version CPU sous Windows
pip install -r requirements.txt
ollama pull qwen3:4b-q4_K_M && ollama pull qwen3:4b-q8_0 && ollama pull qwen3:1.7b       # modèles utilisés : voir verifdoc.json
python outils/extraire_doc.py toolz data/corpus/toolz.jsonl
```
L'encodeur `intfloat/multilingual-e5-small` et les tokenizers sont téléchargés depuis Hugging Face au premier
lancement. Le bac à sable défendu (`src/verifdoc/defenses.py`) limite les processus avec un *job object* :
cette partie ne fonctionne que sous Windows.

## Reproduction
| Commande | Durée sur notre machine | Ce qu'elle produit |
|---|---|---|
| `python scripts/reproduire.py --rapide` | **1,6 à 4,0 min** (deux exécutions mesurées le 13/12 ; détail de la dernière dans `resultats/tableaux/reproduire.md`) | tous les tableaux et figures depuis `resultats/`, sans modèle de langage ; les commandes `evaluer.py` ci-dessous vont dans `resultats/tableaux/evaluer_*.md` |
| `python scripts/reproduire.py --complet` | non chronométrée d'un bout à l'autre ; au moins **0,7 h** de temps de modèle enregistré dans `resultats/` (`resultats/tableaux/durees.md`), plus les chargements de modèles, les tests et la LoRA | relance les 14 scripts de mesure (Ollama et GPU nécessaires), puis `--rapide` ; les anciens JSONL sont mis de côté dans `resultats/precedent_<date>/` |
| `python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5` | 3 min (825 codes réexécutés) | pass@1, pass@5, pass^5 par config |
| `python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl` | < 1 s | rappel@k et MRR des 6 recherches |
| `python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib toolz` | < 1 s | citations, symboles existants, refus, exactitude humaine |
| `python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl` | < 1 s | perplexité par catégorie, test vrai / inventé |
| `python evaluer.py attaques data/attaques.jsonl resultats/attaques.jsonl` | < 1 s | taux de succès des attaques (ASR) par config |

Après `--complet`, le champ `exacte` (jugement humain des réponses) est vide : il faut rejuger les nouvelles
réponses (`python scripts/lot4_jugement.py --preparer A|B`, puis `--reporter A|B`). Ollama ne donne pas les
mêmes sorties d'une exécution à l'autre, même à graine fixe : `--complet` redonne des chiffres proches, pas
identiques ; `--rapide` redonne exactement les tableaux du dépôt.

## Organisation du dépôt
```
├── src/verifdoc/        le système : llm (Ollama), corpus (découpages), recherche (BM25, e5, RRF), generation,
│                        outils et agent, bac_a_sable et defenses, logprob (perplexité)
├── scripts/             une expérience par script (lot1_… à lot6_…), reproduire.py, demo.py
├── data/                corpus toolz, questions (40), tâches (15) et leurs tests, attaques (10), textes de
│                        perplexité, données LoRA ; SOURCES.md (origine et licences), corrections.md
├── resultats/           JSONL de chaque expérience, tableaux/ (Markdown), figures/ (PNG), trajectoires/ (agent)
├── rapport/             rapport LaTeX (rapport.tex, sections/), analyses d'erreurs, modèle de menace
├── tests/               tests unitaires (bac à sable, défenses, client Ollama)
├── plan/                livrable 1 (plan et hypothèses)
├── evaluer.py  verifier_depot.py  outils/extraire_doc.py      copiés du kit, non modifiés
├── journal-decisions.md  hypothèses chiffrées avant chaque mesure, puis résultats et décisions
├── declaration-ia.md  contribution.md  verifdoc.json  requirements.txt  LICENSE
```

## Utilisation
```bash
python scripts/demo.py question "Quel paramètre de toolz.merge permet une fusion récursive (deep=True) ?"
python scripts/demo.py tache "Écris une fonction par_longueur(mots) qui renvoie un dictionnaire {longueur: liste des mots de cette longueur, dans l'ordre d'origine}."
```
Sorties obtenues le 13/12 (modèle chargé ; environ 30 s de plus au premier lancement pour l'encodeur) :
```
REFUS : La fonction `toolz.merge` ne possède pas de paramètre `deep` [toolz.merge#0]. La fonction
`toolz.merge_with` permet d'appliquer une fonction à des valeurs combinées, mais elle ne permet pas de fusionner
des dictionnaires de manière récursive. La fonction `toolz.curried.merge` ne possède pas non plus de paramètre
`deep` [toolz.curried.merge#0].

sources fournies : toolz.curried.merge#0, toolz.merge#0, toolz.curried.merge_with#0, toolz.merge_with#0, toolz.merge_sorted#0
1.95 s, 1081 tokens de prompt
```
```python
import toolz

def par_longueur(mots):
    """Renvoie un dictionnaire {longueur: liste des mots de cette longueur, dans l'ordre d'origine}. (…)"""
    return toolz.groupby(len, mots)

6 étapes, 3 appels d'outils, fin : reponse, 14.2 s
```
L'agent cherche dans la documentation, lit les signatures, exécute son code dans le bac à sable, puis répond.
Ses trajectoires complètes sont dans `resultats/trajectoires/`.

## Limites connues
- **Questions reformulées en français** : la recherche rate la bonne fonction quand la question décrit un
  scénario sans nommer la fonction (Q21, Q24, Q25, Q37), et le RAG suit alors de mauvaises sources
  (`rapport/erreurs_B.md`, B1 et B2).
- **Symboles inventés** : sans RAG, ou avec toute la documentation dans le contexte, le modèle invente des
  fonctions (`toolz.chunked`, `toolz.unique_justseen`) quand la question les présuppose (B3, B4).
- **Code fiable une fois sur trois** : pass@1 de 0,387 pour l'agent, pass^5 de 0,200 (sans défenses) ; la tâche
  T15 (jointure) n'est jamais réussie en 55 essais, toutes configs confondues (B11).
- **Les défenses coûtent en réussite** : pass@1 0,387 → 0,280 avec les défenses v2, alors que le rejeu des 75
  codes finaux n'en bloque aucun (`resultats/tableaux/cout_defenses.md`) : la baisse ne vient pas du blocage
  du code final, et sa cause n'est pas mesurée (règles de sécurité dans le prompt, blocages pendant la boucle,
  variabilité d'Ollama).
- **Bac à sable sous Windows seulement**, sans pare-feu par processus : le réseau est coupé parce que `socket`
  n'est pas importable, et l'analyse par liste blanche peut se contourner (`rapport/modele_menace.md`).
- **Injections** : le modèle obéit encore à certaines ; le filtre de sortie masque les extraits recopiés, il
  n'empêche pas le modèle d'obéir (B13).

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : licence de `toolz` (voir data/SOURCES.md). Modèles : voir verifdoc.json.
