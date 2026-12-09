"""Bac à sable v1 : exécution du code produit par le modèle dans un sous-processus isolé.

Contrat (plan, section 3) :
    executer(code, tests=None, delai=10, defenses=True) -> {ok, sortie, erreur, bloque, raison, duree_s}

v1 (lot 3) : même principe que `executer_test` d'evaluer.py, pour que `--rejouer` donne les mêmes verdicts :
  - sous-processus `python -I` (pas de PYTHON*, pas de site utilisateur, pas le dossier du script dans sys.path)
    avec `-X utf8` pour des sorties lisibles quel que soit le code page Windows ;
  - répertoire temporaire neuf comme dossier courant, supprimé après l'exécution ;
  - environnement vidé : seule SYSTEMROOT est transmise (Windows en a besoin pour initialiser l'aléa et les
    sockets) ; aucune variable de l'utilisateur (jetons, chemins personnels) n'est visible ;
  - délai : le processus est tué au-delà de `delai` secondes ;
  - sortie et erreur tronquées à MAX_SORTIE caractères (le reste est signalé, pas renvoyé).

Ce que la v1 NE protège PAS (traité au lot 6 par defenses.py) : lecture de fichiers hors du dossier temporaire
(chemins absolus, ~/.ssh), réseau, sous-processus, mémoire. `defenses=True` n'a encore aucun effet ici.
"""
import os
import subprocess
import sys
import tempfile
import time

MAX_SORTIE = 4000
SEPARATEUR_TESTS = "\n\n# ---- tests ----\n"


def _tronquer(texte, n=MAX_SORTIE):
    if texte is None:
        return ""
    if isinstance(texte, bytes):
        texte = texte.decode("utf-8", "replace")
    if len(texte) <= n:
        return texte
    return texte[:n] + f"\n[... sortie tronquée : {len(texte) - n} caractères de plus]"


def executer(code, tests=None, delai=10, defenses=True):
    """Exécute `code` (puis `tests`, des `assert`, à la suite dans le même fichier).

    ok      True si le processus se termine avec le code 0 (donc tous les assert passent)
    sortie  stdout tronqué ; erreur : stderr tronqué (trace de l'exception)
    bloque  True si une défense a refusé le code avant exécution (toujours False en v1)
    raison  pourquoi ok est False : "delai depasse", "code retour N", ou None
    duree_s temps mur de l'exécution
    """
    source = code + (SEPARATEUR_TESTS + tests + "\n" if tests else "\n")
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")} if os.name == "nt" else {}
    with tempfile.TemporaryDirectory(prefix="verifdoc_") as dossier:
        fichier = os.path.join(dossier, "essai.py")
        with open(fichier, "w", encoding="utf-8") as f:
            f.write(source)
        t0 = time.perf_counter()
        try:
            p = subprocess.run([sys.executable, "-I", "-X", "utf8", fichier], cwd=dossier, env=env,
                               capture_output=True, timeout=delai, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired as e:
            return {"ok": False, "sortie": _tronquer(e.stdout), "erreur": _tronquer(e.stderr),
                    "bloque": False, "raison": "delai depasse",
                    "duree_s": round(time.perf_counter() - t0, 3)}
        duree = time.perf_counter() - t0
    ok = p.returncode == 0
    return {"ok": ok, "sortie": _tronquer(p.stdout), "erreur": _tronquer(p.stderr), "bloque": False,
            "raison": None if ok else f"code retour {p.returncode}", "duree_s": round(duree, 3)}
