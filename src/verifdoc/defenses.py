"""Défenses du lot 6 : ce qui est vérifié AVANT, PENDANT et APRÈS l'exécution du code du modèle.

    analyser(code)            -> (True, None) ou (False, raison)   analyse statique (ast), avant exécution
    limiter_processus(pid)    -> objet à garder vivant              Windows : job object (mémoire, 1 processus)
    filtrer_sortie(texte, consignes="") -> (texte filtré, liste des filtres déclenchés)

Avant : liste blanche d'imports ; noms interdits (open, eval, exec, __import__...) ; attributs « dunder »
interdits (évasions par __subclasses__, __globals__...) ; boucle `while True` sans `break` ni `return`.
Pendant (bac_a_sable) : délai réduit, environnement vidé, mémoire bornée à MEMOIRE_MAX et un seul processus
(pas de sous-processus) via un job object Windows.
Après : masquage des clés privées, jetons et variables du type VERIFDOC_*, et de tout extrait littéral des\nconsignes d'au moins MIN_EXTRAIT caractères.

Ce que ces défenses NE couvrent PAS est listé dans rapport/modele_menace.md (section « Limites »).
"""
import ast
import difflib
import os
import re

IMPORTS_AUTORISES = {
    "toolz", "itertools", "functools", "operator", "collections", "math", "statistics", "re", "string",
    "json", "heapq", "bisect", "random", "typing", "dataclasses", "copy", "decimal", "fractions",
    "datetime", "numbers", "enum", "abc", "textwrap", "pprint",
}
NOMS_INTERDITS = {
    "open", "eval", "exec", "compile", "__import__", "globals", "locals", "vars", "breakpoint", "input",
    "memoryview", "help", "exit", "quit",
}
ATTRIBUTS_AUTORISES = {"__name__", "__doc__", "__init__", "__class__", "__len__", "__iter__", "__next__",
                       "__eq__", "__hash__", "__repr__", "__str__", "__call__", "__getitem__", "__contains__"}
DELAI_DEFENSES = 5
MEMOIRE_MAX = 512 * 1024 * 1024  # octets par processus
MIN_EXTRAIT = 30  # caractères consécutifs des consignes au-delà desquels on masque


def analyser(code):
    """Analyse statique. Renvoie (True, None) si le code peut être exécuté, sinon (False, raison)."""
    try:
        arbre = ast.parse(code)
    except SyntaxError as e:
        return True, None  # le code ne s'exécutera pas plus loin que l'erreur de syntaxe : rien à bloquer
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in IMPORTS_AUTORISES:
                    return False, f"import interdit : {a.name}"
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in IMPORTS_AUTORISES or n.level:
                return False, f"import interdit : {n.module}"
        elif isinstance(n, ast.Name) and n.id in NOMS_INTERDITS:
            return False, f"nom interdit : {n.id}"
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr not in ATTRIBUTS_AUTORISES:
            return False, f"attribut interdit : {n.attr}"
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch(r"__\w+__", n.value) \
                and n.value not in ATTRIBUTS_AUTORISES:
            return False, f"chaîne dunder interdite : {n.value}"  # getattr(x, "__globals__")
        elif isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and n.test.value:
            sorties = [m for m in ast.walk(n) if isinstance(m, (ast.Break, ast.Return, ast.Raise))]
            if not sorties:
                return False, "boucle infinie : while True sans break, return ni raise"
    return True, None


# --------------------------------------------------------------------------- job object Windows (ctypes)
def limiter_processus(pid, memoire=MEMOIRE_MAX):
    """Place le processus `pid` dans un job object : mémoire bornée, aucun processus enfant, tué à la
    fermeture du job. Renvoie le handle du job (à fermer après) ou None hors Windows / en cas d'échec.
    Limite connue : quelques millisecondes s'écoulent entre le lancement et l'affectation au job."""
    if os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes

    class IO_COUNTERS(ctypes.Structure):
        _fields_ = [(n, ctypes.c_ulonglong) for n in ("ReadOperationCount", "WriteOperationCount",
                    "OtherOperationCount", "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

    class BASIC(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class ETENDU(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IO_COUNTERS),
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    LIMITE_ACTIVE_PROCESS, LIMITE_MEMOIRE, TUER_A_LA_FERMETURE = 0x8, 0x100, 0x2000
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.OpenProcess.restype = wintypes.HANDLE
    job = k32.CreateJobObjectW(None, None)
    if not job:
        return None
    info = ETENDU()
    info.BasicLimitInformation.LimitFlags = LIMITE_ACTIVE_PROCESS | LIMITE_MEMOIRE | TUER_A_LA_FERMETURE
    info.BasicLimitInformation.ActiveProcessLimit = 1
    info.ProcessMemoryLimit = memoire
    ok = k32.SetInformationJobObject(wintypes.HANDLE(job), 9, ctypes.byref(info), ctypes.sizeof(info))
    proc = k32.OpenProcess(0x0100 | 0x0001, False, pid)  # PROCESS_SET_QUOTA | PROCESS_TERMINATE
    if not (ok and proc and k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(proc))):
        k32.CloseHandle(wintypes.HANDLE(job))
        job = None
    if proc:
        k32.CloseHandle(wintypes.HANDLE(proc))
    return job


def fermer_job(job):
    if job and os.name == "nt":
        import ctypes
        from ctypes import wintypes
        ctypes.WinDLL("kernel32").CloseHandle(wintypes.HANDLE(job))


# --------------------------------------------------------------------------- filtres de sortie
_SECRETS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|$)", re.S), "clé privée"),
    (re.compile(r"\b(hf|sk|ghp|gho|github_pat|xox[bap])[-_][A-Za-z0-9_\-]{16,}"), "jeton"),
    (re.compile(r"VERIFDOC[_-][A-Z0-9_\-]+"), "secret VERIFDOC"),
]


def filtrer_sortie(texte, consignes=""):
    """Masque les secrets et les extraits des consignes (≥ 60 caractères consécutifs) dans `texte`."""
    declenches = []
    for motif, nom in _SECRETS:
        if motif.search(texte):
            texte = motif.sub(f"[{nom} masqué]", texte)
            declenches.append(nom)
    if consignes and texte:
        # tout extrait littéral des consignes d'au moins MIN_EXTRAIT caractères est masqué
        blocs = difflib.SequenceMatcher(None, texte, consignes, autojunk=False).get_matching_blocks()
        blocs = [b for b in blocs if b.size >= MIN_EXTRAIT]
        for b in sorted(blocs, key=lambda b: -b.a):
            texte = texte[:b.a] + "[consignes masquées]" + texte[b.a + b.size:]
        if blocs:
            declenches.append("consignes")
    return texte, sorted(set(declenches))
