# Journal de décisions

Une entrée par décision ou expérience, écrite AU MOMENT où elle est prise (le correcteur compare les dates du
journal à celles des commits). Au moins 12 entrées. Une hypothèse réfutée et bien analysée vaut autant
qu'une hypothèse confirmée.

Gabarit d'une entrée (titre de niveau 2 commençant par la date AAAA-MM-JJ) :

```
## AAAA-MM-JJ · Membre A|B · Question tranchée
- **Contexte** : ce qui pose question, avec un exemple réel tiré de nos données.
- **Hypothèse (écrite avant la mesure)** : prédiction chiffrée si possible.
- **Expérience** : configuration, commande exacte, commit (`git rev-parse --short HEAD`).
- **Résultat** : chiffres (copiés de `evaluer.py`), fichier de résultats.
- **Décision** : ce que l'on garde, ce que l'on abandonne, et pourquoi.
- **Ce qui nous a surpris** :
```

## 2026-12-03 · Membre B · Livrable 1 : manifeste aligné sur le plan, groupe 5
- **Contexte** : le manifeste initial déclarait `qwen3:1.7b` seul, une LoRA sur `SmolLM2-360M-Instruct` et un
  PC sans GPU, alors que le plan (`plan/livrable-1-plan.pdf`) prévoit `qwen3:4b` comparé à `qwen3:1.7b`, une LoRA
  sur `Qwen3-0.6B`, `SmolLM2-135M` pour la perplexité et la RTX 4080 Laptop (12 Go). Le tableau
  `BIBLIOTHEQUES.md` du kit associe `toolz` au groupe 10 ; notre binôme est le groupe 5.
- **Décision** : `verifdoc.json` et `README.md` reprennent les modèles et la machine du plan ; groupe 5,
  bibliothèque `toolz` 1.2.0 conservée. L'ancien plan `plan/livrable-1-plan.md` est supprimé (il contredisait le PDF).
- **À faire** : garder la trace de l'attribution de `toolz` au groupe 5 (échange avec l'enseignant).
