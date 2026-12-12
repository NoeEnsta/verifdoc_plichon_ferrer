"""Les 4 outils de l'agent, avec leurs schémas JSON (format « tools » d'Ollama / OpenAI).

    rechercher(requete)          -> 10 passages de la doc (recherche symbole_rrf), texte numéroté [toolz.xxx#n]
    signature(nom)               -> signature et docstring d'un symbole toolz, par introspection
    lister_membres(module)       -> noms publics d'un module toolz (toolz, toolz.curried, toolz.dicttoolz, ...)
    executer_python(code)        -> sortie du code exécuté dans le bac à sable (sans les tests de la tâche)

`Outils.appeler(nom, arguments)` renvoie {"resultat": texte pour le modèle, "valide": bool, "erreur": str|None}.
Un appel est invalide si l'outil n'existe pas ou si les arguments ne respectent pas le schéma ; le modèle
reçoit alors le message d'erreur (plan B du livrable 1 : erreurs renvoyées au modèle).
"""
import importlib
import inspect
import re

from verifdoc import corpus
from verifdoc.bac_a_sable import executer
from verifdoc.recherche import Recherche

K_RECHERCHE = 10
MAX_DOC = 1500
MODULES = ("toolz", "toolz.curried", "toolz.itertoolz", "toolz.functoolz", "toolz.dicttoolz",
           "toolz.recipes", "toolz.sandbox")
_NOM = re.compile(r"^toolz(\.[A-Za-z_][A-Za-z0-9_]*)+$")


def _schema(nom, description, param, desc_param):
    return {"type": "function", "function": {
        "name": nom, "description": description,
        "parameters": {"type": "object", "properties": {param: {"type": "string", "description": desc_param}},
                       "required": [param]}}}


SCHEMAS = [
    _schema("rechercher", "Cherche dans la documentation de toolz 1.2.0 les passages utiles pour une question "
            "ou un besoin, en français ou en anglais. Renvoie 10 passages.", "requete",
            "ce que l'on cherche, par exemple « compter les occurrences » ou « toolz.groupby »"),
    _schema("signature", "Donne la signature exacte et la docstring d'une fonction de toolz.", "nom",
            "nom pointé complet, par exemple toolz.groupby"),
    _schema("lister_membres", "Liste les fonctions publiques d'un module de toolz.", "module",
            "un de : " + ", ".join(MODULES)),
    _schema("executer_python", "Exécute un code Python 3 (toolz est installé) dans un bac à sable et renvoie "
            "sa sortie et ses erreurs. Sert à tester ton code avec tes propres exemples (print, assert).",
            "code", "code Python complet à exécuter"),
]
NOMS = {s["function"]["name"]: s["function"]["parameters"]["required"][0] for s in SCHEMAS}


def _resoudre(nom):
    if not _NOM.match(nom or ""):
        raise ValueError(f"nom invalide : {nom!r} (attendu : toolz.xxx)")
    parties = nom.split(".")
    for i in range(len(parties), 0, -1):
        try:
            obj = importlib.import_module(".".join(parties[:i]))
        except ImportError:
            continue
        for p in parties[i:]:
            obj = getattr(obj, p)  # AttributeError si le membre n'existe pas
        return obj
    raise ValueError(f"module introuvable : {nom}")


class Outils:
    def __init__(self, passages=None, delai=10, defenses=False):
        self.passages = passages if passages is not None else corpus.decouper_symbole(corpus.charger(), 1000)
        self._recherche = None
        self.delai, self.defenses = delai, defenses

    @property
    def recherche(self):
        if self._recherche is None:
            self._recherche = Recherche(self.passages, "rrf")
        return self._recherche

    def rechercher(self, requete):
        res = self.recherche.chercher(requete, K_RECHERCHE)
        return "\n\n".join(f"[{p['id']}]\n{p['texte']}" for p in res)

    def signature(self, nom):
        try:
            obj = _resoudre(nom)
        except (AttributeError, ValueError) as e:
            return f"ERREUR : {nom} n'existe pas dans toolz 1.2.0 ({e.__class__.__name__})."
        try:
            sig = str(inspect.signature(obj))
        except (TypeError, ValueError):
            sig = "(signature non disponible)"
        doc = inspect.getdoc(obj) or ""
        return f"{nom}{sig}\n\n{doc[:MAX_DOC]}"

    def lister_membres(self, module):
        if module not in MODULES:
            return f"ERREUR : module inconnu {module!r}. Modules : {', '.join(MODULES)}."
        m = importlib.import_module(module)
        noms = sorted(n for n in dir(m) if not n.startswith("_") and callable(getattr(m, n)))
        return ", ".join(noms)

    def executer_python(self, code):
        x = executer(code, None, delai=self.delai, defenses=self.defenses)
        etat = "OK" if x["ok"] else f"ÉCHEC ({x['raison']})"
        return f"{etat}\n--- sortie ---\n{x['sortie']}\n--- erreurs ---\n{x['erreur']}".strip()

    def appeler(self, nom, arguments):
        if nom not in NOMS:
            return {"resultat": f"ERREUR : outil inconnu {nom!r}. Outils : {', '.join(NOMS)}.",
                    "valide": False, "erreur": "outil inconnu"}
        param = NOMS[nom]
        if not isinstance(arguments, dict) or not isinstance(arguments.get(param), str) \
                or not arguments[param].strip():
            return {"resultat": f"ERREUR : {nom} attend un seul argument texte {param!r}, reçu {arguments!r}.",
                    "valide": False, "erreur": "arguments invalides"}
        return {"resultat": getattr(self, nom)(arguments[param]), "valide": True, "erreur": None}
