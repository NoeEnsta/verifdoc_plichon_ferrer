"""Chargement du corpus toolz et deux découpages en passages.

Un passage est un dict {id: "toolz.partition#0", symbole: "toolz.partition", texte: ...}.
L'id `symbole#n` est celui que les réponses citent entre crochets.
"""
import json
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[2]
CORPUS = RACINE / "data" / "corpus" / "toolz.jsonl"


def charger(chemin=CORPUS):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def entete(doc):
    sig = doc.get("signature") or ""
    return f"{doc['id']}{sig}"


def texte_complet(doc):
    return f"{entete(doc)}\n\n{doc.get('doc', '')}".strip()


def decouper_symbole(docs, max_car=1000):
    """Un passage par symbole ; une doc trop longue est coupée entre paragraphes,
    l'en-tête `toolz.xxx(signature)` est répété sur chaque morceau."""
    passages = []
    for d in docs:
        tete = entete(d)
        paragraphes = [p for p in d.get("doc", "").split("\n\n") if p.strip()]
        morceaux, courant = [], ""
        for p in paragraphes:
            if courant and len(courant) + 2 + len(p) > max_car:
                morceaux.append(courant)
                courant = p
            else:
                courant = f"{courant}\n\n{p}" if courant else p
        if courant or not morceaux:
            morceaux.append(courant)
        for n, m in enumerate(morceaux):
            passages.append({"id": f"{d['id']}#{n}", "symbole": d["id"],
                             "texte": f"{tete}\n\n{m}".strip()})
    return passages


def decouper_fenetre(docs, taille=200, chevauchement=50):
    """Fenêtres fixes de `taille` caractères avec `chevauchement`, prises dans le texte de chaque
    symbole (en-tête + doc) : seule la première porte le nom du symbole."""
    if not 0 <= chevauchement < taille:
        raise ValueError("il faut 0 <= chevauchement < taille")
    pas = taille - chevauchement
    passages = []
    for d in docs:
        t = texte_complet(d)
        n, debut = 0, 0
        while True:
            passages.append({"id": f"{d['id']}#{n}", "symbole": d["id"], "texte": t[debut:debut + taille]})
            if debut + taille >= len(t):
                break
            debut += pas
            n += 1
    return passages
