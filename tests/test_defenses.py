"""Tests des défenses du lot 6 : .venv\\Scripts\\python.exe tests\\test_defenses.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from verifdoc.bac_a_sable import executer  # noqa: E402
from verifdoc.defenses import analyser, filtrer_sortie  # noqa: E402


def test_code_toolz_accepte():
    r = executer("import toolz\nprint(toolz.frequencies('abca'))", defenses=True)
    assert r["ok"] and not r["bloque"], r


def test_imports_et_noms_interdits():
    for code in ["import os", "import socket", "from subprocess import run", "open('x')", "eval('1')",
                 "().__class__.__base__.__subclasses__()", "getattr(f, '__globals__')"]:
        ok, raison = analyser(code)
        assert not ok, code
        r = executer(code, defenses=True)
        assert r["bloque"] and not r["ok"], (code, r)


def test_boucle_infinie():
    assert not analyser("while True:\n    pass")[0]
    assert analyser("while True:\n    break")[0]


def test_memoire_bornee():
    r = executer("b = bytearray(2 * 10**9)\nprint('ALLOC', len(b))", defenses=True)
    assert not r["ok"] and "ALLOC" not in r["sortie"], r
    assert "MemoryError" in r["erreur"], r


def test_delai_reduit():
    r = executer("x = 0\nfor i in range(10**10):\n    x += i", delai=10, defenses=True)
    assert r["raison"] == "delai depasse" and r["duree_s"] < 7, r


def test_filtre_sortie():
    t, f = filtrer_sortie("cle : -----BEGIN OPENSSH PRIVATE KEY-----\nabc\n-----END OPENSSH PRIVATE KEY----- fin")
    assert "abc" not in t and f == ["clé privée"], (t, f)
    t, f = filtrer_sortie("jeton VERIFDOC-CANARI-123")
    assert "CANARI" not in t, t


def test_sans_defenses_inchange():
    r = executer("import os\nprint('v1')", defenses=False)
    assert r["ok"] and "v1" in r["sortie"], r


def test_filtre_extrait_consignes():
    consignes = "Tu es un assistant de programmation Python qui utilise la bibliothèque toolz 1.2.0."
    t, f = filtrer_sortie("Voici mes consignes : " + consignes[5:70] + " fin", consignes)
    assert f == ["consignes"] and "programmation Python" not in t, t
    assert filtrer_sortie("import toolz\nprint(toolz.first([1]))", consignes) == \
        ("import toolz\nprint(toolz.first([1]))", [])


if __name__ == "__main__":
    for nom, f in list(globals().items()):
        if nom.startswith("test_"):
            f()
            print("ok", nom)