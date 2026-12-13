"""Compile rapport/rapport.pdf avec, en page de garde, le hash du commit courant.

    python scripts/compiler_rapport.py             # refuse si des fichiers suivis sont modifiés
    python scripts/compiler_rapport.py --brouillon # compile quand même, sans hash

Pour le tag v1.0 : committer tout le contenu final (commit X), lancer ce script (le PDF porte le hash de X),
committer rapport/rapport.pdf seul, puis taguer ce dernier commit v1.0. Il faut pdflatex (MiKTeX ou TeX Live).
"""
import os
import shutil
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "rapport")


def pdflatex():
    trouve = shutil.which("pdflatex")
    miktex = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "MiKTeX", "miktex", "bin", "x64",
                          "pdflatex.exe")
    if trouve:
        return trouve
    if os.path.exists(miktex):
        return miktex
    sys.exit("pdflatex introuvable : installez MiKTeX ou TeX Live.")


def main():
    brouillon = "--brouillon" in sys.argv
    git = lambda *a: subprocess.run(["git", *a], cwd=RACINE, capture_output=True, text=True,
                                    check=True).stdout.strip()
    modifies = [l for l in git("status", "--porcelain", "--untracked-files=no").splitlines()
                if not l.endswith("rapport/rapport.pdf")]
    if modifies and not brouillon:
        sys.exit("fichiers suivis modifiés, committez d'abord (ou --brouillon) :\n" + "\n".join(modifies))
    entree = "rapport.tex" if brouillon else r"\def\hashcommit{%s}\input{rapport.tex}" % git("rev-parse", "HEAD")
    for _ in range(2):  # deux passes pour les renvois
        r = subprocess.run([pdflatex(), "-interaction=nonstopmode", "-halt-on-error", "-jobname=rapport", entree],
                           cwd=DOSSIER, capture_output=True, text=True, encoding="latin-1")
        if r.returncode != 0:
            sys.exit("échec de pdflatex :\n" + r.stdout[-3000:])
    print("rapport/rapport.pdf compilé" + ("" if brouillon else f" (commit {git('rev-parse', '--short', 'HEAD')})"))


if __name__ == "__main__":
    main()
