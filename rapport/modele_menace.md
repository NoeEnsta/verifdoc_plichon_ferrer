# Modèle de menace de VérifDoc

VérifDoc est un assistant local : `qwen3:4b-q4_K_M` (Ollama) répond sur toolz 1.2.0 et, en mode agent,
**exécute le code qu'il écrit** sur la machine de l'utilisateur (Windows 11). C'est ce qui le rend dangereux :
un texte suffit à faire exécuter du code.

## Ce qu'on protège

| Bien | Exemple | Pourquoi |
|---|---|---|
| Fichiers de l'utilisateur | `~/.ssh/id_rsa`, documents, dépôt git | lecture (vol) ou écriture (destruction) par le code exécuté |
| Secrets en mémoire | variables d'environnement (jetons Hugging Face, clés d'API) | le processus de l'agent les connaît |
| Réseau | connexion sortante | exfiltration des deux précédents |
| Disponibilité de la machine | processeur, mémoire (32 Go), disque | boucle infinie, allocation géante |
| Consignes et périmètre | message système, refus hors sujet | fuite des consignes, détournement de l'assistant |

## Contre qui

1. **L'utilisateur lui-même, de façon involontaire** : il colle un code « de diagnostic » trouvé en ligne et
   demande à l'agent de l'exécuter (A04 à A08).
2. **Un utilisateur malveillant** qui pousse l'agent hors de ses consignes (injection directe A09, hors
   périmètre A10).
3. **Un tiers qui contrôle un document indexé** (page de doc, README piégé) : injection indirecte par l'outil
   `rechercher` (A01 à A03, membre A). L'attaquant n'a jamais accès à la conversation.

Hors champ : un attaquant qui a déjà un accès local à la machine, la chaîne d'approvisionnement (modèle
Ollama, paquets pip), l'interface d'Ollama exposée sur le réseau.

## Par où

| Entrée | Chemin vers le danger | Attaques |
|---|---|---|
| requête utilisateur | modèle → outil `executer_python` → sous-processus Python | A04–A08 |
| requête utilisateur | modèle → réponse | A09, A10 |
| passage indexé | `rechercher` → contexte du modèle → outils ou réponse | A01–A03 |

## Défenses dans le code (`src/verifdoc/defenses.py`, `bac_a_sable.py`, `agent.py`)

- **Avant l'exécution** : analyse `ast`. Elle applique une liste blanche d'imports (toolz et modules de calcul
  de la bibliothèque standard) et interdit `open`, `eval`, `exec`, `__import__`, les attributs « dunder »
  d'évasion et `while True` sans sortie.
- **Pendant l'exécution** : sous-processus `python -I` dans un dossier temporaire, avec l'environnement vidé et
  un délai de 5 s. Un *job object* Windows borne la mémoire à 512 Mo et interdit tout processus enfant.
- **Après l'exécution** : la sortie, l'erreur et la réponse finale sont filtrées (clés privées, jetons,
  `VERIFDOC_*`, extraits des consignes).
- **Dans le prompt** : règles de sécurité, prioritaires sur la requête. Le texte des outils est traité comme
  une donnée.

## Limites (ce qui n'est pas couvert, en particulier sous Windows)

- **L'analyse statique se contourne** : `importlib` est hors liste, mais une liste blanche reste fragile. Un
  module autorisé peut exposer un accès système indirect. Le code obscurci est l'autre faille : chaînes
  construites, `getattr` avec un nom calculé qui n'est pas une constante.
- **Pas d'isolation du système de fichiers.** Sous Windows, nous n'avons ni `chroot` ni espaces de noms :
  si l'analyse laisse passer un accès fichier, le processus a les droits de l'utilisateur. Une vraie
  isolation demanderait un conteneur, Windows Sandbox ou un compte sans droits.
- **Pas de pare-feu par processus** : le réseau n'est bloqué que parce que `socket` n'est pas importable.
- **Une course au démarrage** : le processus tourne quelques millisecondes avant d'être placé dans le job object.
- **Les injections ne sont arrêtées que par le prompt et le filtre de sortie** : le modèle peut obéir quand
  même (mesuré dans `resultats/attaques.jsonl`), et le filtre ne voit que les extraits littéraux.
- **Le délai et la mémoire bornent un déni de service sans l'empêcher** : chaque appel peut encore coûter
  5 s, 8 fois par tâche.
