"""Tests de src/verifdoc/bac_a_sable.py (v1).

    python tests/test_bac_a_sable.py        (ou : python -m pytest tests/test_bac_a_sable.py)
"""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc.bac_a_sable import MAX_SORTIE, executer  # noqa: E402

CODE = "import toolz\n\ndef paquets(seq, n):\n    return list(toolz.partition_all(n, seq))\n"


def test_tests_reussis():
    r = executer(CODE, "assert paquets([1, 2, 3], 2) == [(1, 2), (3,)]", defenses=False)
    assert r["ok"] and r["raison"] is None and not r["bloque"], r


def test_assert_echoue():
    r = executer(CODE, "assert paquets([1, 2, 3], 2) == [(1, 2)]", defenses=False)
    assert not r["ok"] and "AssertionError" in r["erreur"] and r["raison"] == "code retour 1", r


def test_delai():
    r = executer("while True:\n    pass\n", delai=2, defenses=False)
    assert not r["ok"] and r["raison"] == "delai depasse" and r["duree_s"] < 10, r


def test_sortie_tronquee():
    r = executer("print('x' * 100000)", defenses=False)
    assert r["ok"] and len(r["sortie"]) < MAX_SORTIE + 100 and "sortie tronquée" in r["sortie"], len(r["sortie"])


def test_isolation():
    # environnement vidé, dossier courant temporaire, dépôt absent de sys.path (python -I)
    code = ("import os, sys\n"
            "print(sorted(os.environ))\n"
            "print(os.getcwd())\n"
            "assert 'USERPROFILE' not in os.environ and 'PATH' not in os.environ\n"
            "assert 'verifdoc_' in os.getcwd()\n"
            f"assert not any(p.rstrip('/\\\\').endswith('src') for p in sys.path)\n"
            "print('accents : é à ç')\n")
    r = executer(code, defenses=False)
    assert r["ok"], r
    assert "accents : é à ç" in r["sortie"]


if __name__ == "__main__":
    for nom, f in list(globals().items()):
        if nom.startswith("test_"):
            f()
            print("ok", nom)
    print("OK")
