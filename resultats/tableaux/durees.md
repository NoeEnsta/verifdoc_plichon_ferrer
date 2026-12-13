# Temps de modèle enregistré dans resultats/

Somme et médiane du champ `latence_s` (un appel ou un essai complet d'agent) des lignes produites par chaque script de mesure, sur la RTX 4080 Laptop. Ne compte ni le chargement des modèles ni l'exécution des tests : c'est un minimum de la durée réelle de --complet.

| script | lignes | temps de modèle total | latence médiane (s) |
|---|---|---|---|
| lot3_decodage.py | 300 | 3 min | 0.50 |
| lot3_quantif.py | 150 | 2 min | 0.70 |
| lot4_generation.py | 120 | 3 min | 1.42 |
| lot4_parametre_k.py | 160 | 2 min | 0.78 |
| lot5_taches.py (seul, rag_un_coup) | 150 | 3 min | 0.87 |
| lot5_taches.py (agent, agent_defenses, agent_defenses_v2) | 225 | 27 min | 6.05 |
| lot6_attaques.py | 30 | 4 min | 4.17 |
| **total** | | **0.7 h** | |
