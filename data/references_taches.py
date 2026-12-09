"""Solutions de référence des tâches de data/taches.jsonl (une fonction par tâche).

La docstring de chaque fonction commence par l'identifiant de la tâche (« T09 ») : c'est ainsi que
scripts/verifier_taches.py retrouve la référence d'une tâche. Le nom de la fonction est celui imposé par
l'énoncé. Ces solutions ne sont jamais montrées au modèle.

T01–T08 : Noé (membre A) ; T09–T15 : Thomas (membre B).
"""
import toolz


# ---------------------------------------------------------------- T01–T08 (membre A)

def extraire_champ(records, cle, defaut=toolz.itertoolz.no_default):
    """T01 : valeur de cle dans chaque dictionnaire ; KeyError si absente et defaut non fourni."""
    return list(toolz.pluck(cle, records, defaut))


def extremites(seq):
    """T02 : (premier, dernier) élément évalué comme vrai, (None, None) s'il n'y en a aucun."""
    vrais = list(filter(None, seq))
    if not vrais:
        return (None, None)
    return (toolz.first(vrais), toolz.last(vrais))


def tronquer_et_sauter(seq, n_sauter, n_garder):
    """T03 : sauter n_sauter éléments puis en garder au plus n_garder (marche sur un itérateur)."""
    return list(toolz.take(n_garder, toolz.drop(n_sauter, seq)))


def filtrer_cles_et_projeter(d, cles_autorisees):
    """T04 : garder les clés autorisées et mettre leurs valeurs au carré."""
    return toolz.valmap(lambda v: v * v, toolz.keyfilter(lambda k: k in cles_autorisees, d))


def lots_avec_reste(seq, taille):
    """T05 : lots de taille fixe en gardant le reliquat (partition_all, pas partition qui le perd)."""
    return list(toolz.partition_all(taille, seq))


def pipeline_composition(valeurs):
    """T06 : garder les pairs, ajouter 1, inverser ; compose applique ses fonctions de droite à gauche."""
    f = toolz.compose(
        lambda s: list(reversed(s)),
        lambda s: [x + 1 for x in s],
        lambda s: [x for x in s if x % 2 == 0],
    )
    return f(valeurs)


def top_par_categorie(items, cle_cat, cle_score, k):
    """T07 : regrouper par catégorie puis garder les k plus grands scores de chaque groupe."""
    groupes = toolz.groupby(cle_cat, items)
    return toolz.valmap(lambda g: list(toolz.topk(k, toolz.pluck(cle_score, g))), groupes)


def maj_chemin_securise(data, chemin, fn):
    """T08 : mise à jour imbriquée sans modifier data ; les clés manquantes sont créées."""
    return toolz.update_in(data, list(chemin), fn)


# ---------------------------------------------------------------- T09–T15 (membre B)

def occurrences_frequentes(seq, min_occ=2):
    """T09 : compter les éléments et ne garder que ceux vus au moins min_occ fois."""
    return toolz.valfilter(lambda n: n >= min_occ, toolz.frequencies(seq))


def extraire(donnees, chemin, defaut=None):
    """T10 : valeur au bout d'un chemin de clés, defaut si absente."""
    return toolz.get_in(chemin, donnees, defaut)


def fusionner_sommes(dicts):
    """T11 : fusion de dictionnaires en additionnant les valeurs des clés communes."""
    return toolz.merge_with(sum, dicts)


def totaux_par_categorie(lignes):
    """T12 : total des montants par catégorie à partir de paires (categorie, montant)."""
    return toolz.reduceby(toolz.first, lambda total, ligne: total + ligne[1], lignes, 0)


def scores_valides(notes, seuil, plafond=20):
    """T13 : garder les notes >= seuil puis les plafonner."""
    return toolz.valmap(lambda v: min(v, plafond), toolz.valfilter(lambda v: v >= seuil, notes))


def uniques_aplatis(listes):
    """T14 : aplatir des listes de paires (id, valeur), première occurrence de chaque id."""
    return list(toolz.unique(toolz.concat(listes), key=toolz.first))


def compter_par_ville(users, achats):
    """T15 : nombre d'achats par ville, en joignant (user_id, ville) aux user_id des achats."""
    paires = toolz.join(toolz.first, users, toolz.identity, achats)
    return toolz.countby(lambda paire: paire[0][1], paires)
