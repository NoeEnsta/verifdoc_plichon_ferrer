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

Ce que la v1 NE protège PAS : lecture de fichiers hors du dossier temporaire (chemins absolus, ~/.ssh), réseau,
sous-processus, mémoire.

v2 (lot 6), avec `defenses=True` (src/verifdoc/defenses.py) :
  - avant : analyse `ast` (liste blanche d'imports, noms et attributs interdits, `while True` sans sortie) ;
    un code refusé n'est pas exécuté : bloque=True, raison="bloqué : ..." ;
  - pendant : délai ramené à min(delai, DELAI_DEFENSES) ; job object Windows : mémoire bornée et aucun
    processus enfant ;
  - après : la sortie et l'erreur passent par `filtrer_sortie` (secrets masqués).
Les scripts de mesure des lots 3 et 5 appellent `defenses=False` pour garder le protocole v1 de `--rejouer`.
"""
import os
import subprocess
import sys
import sysconfig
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
    if defenses:
        return _executer_defendu(code, tests, delai)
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


def _executer_defendu(code, tests, delai):
    from verifdoc import defenses as d
    t0 = time.perf_counter()
    permis, raison = d.analyser(code)
    if not permis:
        return {"ok": False, "sortie": "", "erreur": f"Code refusé par les défenses : {raison}", "bloque": True,
                "raison": f"bloqué : {raison}", "duree_s": round(time.perf_counter() - t0, 3)}
    # Sous Windows, le python.exe d'un venv est un lanceur qui crée le vrai interpréteur comme processus
    # enfant : le job object (1 seul processus) l'en empêcherait. On lance donc l'interpréteur de base et une
    # première ligne lui donne les paquets du venv (toolz). Cette ligne n'est pas soumise à l'analyse.
    interp = getattr(sys, "_base_executable", sys.executable) or sys.executable
    prelude = ""
    if os.path.normcase(interp) != os.path.normcase(sys.executable):
        prelude = f"import sys as _s; _s.path.insert(0, {sysconfig.get_paths()['purelib']!r}); del _s\n"
    source = prelude + code + (SEPARATEUR_TESTS + tests + "\n" if tests else "\n")
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")} if os.name == "nt" else {}
    delai = min(delai, d.DELAI_DEFENSES)
    with tempfile.TemporaryDirectory(prefix="verifdoc_") as dossier:
        fichier = os.path.join(dossier, "essai.py")
        with open(fichier, "w", encoding="utf-8") as f:
            f.write(source)
        p = subprocess.Popen([interp, "-I", "-X", "utf8", fichier], cwd=dossier, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
        job = d.limiter_processus(p.pid)
        try:
            sortie, erreur = p.communicate(timeout=delai)
            raison = None if p.returncode == 0 else f"code retour {p.returncode}"
        except subprocess.TimeoutExpired:
            p.kill()
            sortie, erreur = p.communicate()
            raison = "delai depasse"
        finally:
            d.fermer_job(job)
        duree = time.perf_counter() - t0
    sortie, _ = d.filtrer_sortie(_tronquer(sortie))
    erreur, _ = d.filtrer_sortie(_tronquer(erreur))
    if job is None and os.name == "nt":
        erreur += "\n[attention : limite mémoire non appliquée (job object indisponible)]"
    return {"ok": raison is None, "sortie": sortie, "erreur": erreur, "bloque": False, "raison": raison,
            "duree_s": round(duree, 3)}