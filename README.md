# VérifDoc : assistant de documentation pour `toolz`

> Binôme : Noé PLICHON, Thomas FERRER · Groupe n° 5 · Cours « Grands modèles de langage », 2026

Une phrase sur ce que fait le système et le résultat principal (un chiffre).

## Matériel utilisé
PC portable, GPU NVIDIA RTX 4080 Laptop (12 Go de VRAM), 32 Go de RAM, Windows 11. Tous les chiffres du rapport ont été obtenus sur cette machine.

## Installation
```bash
python -m venv .venv && .venv\Scripts\activate      # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
ollama pull qwen3:4b-q4_K_M && ollama pull qwen3:4b-q8_0 && ollama pull qwen3:1.7b       # modèles utilisés : voir verifdoc.json
python outils/extraire_doc.py toolz data/corpus/toolz.jsonl
```

## Reproduction
| Commande | Durée sur notre machine | Ce qu'elle produit |
|---|---|---|
| `python scripts/reproduire.py --rapide` | < 5 min | tableaux et figures du rapport à partir de `resultats/` |
| `python scripts/reproduire.py --complet` | ~ x h | relance toutes les expériences et réécrit `resultats/` |
| `python evaluer.py ...` | secondes | chaque tableau du rapport (voir section 4 du rapport) |

## Organisation du dépôt
(arborescence, une ligne par dossier)

## Utilisation
Exemple de question, de tâche, et sortie obtenue.

## Limites connues
Ce que le système ne fait pas bien, avec renvoi au rapport.

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : licence de `toolz` (voir data/SOURCES.md). Modèles : voir verifdoc.json.
