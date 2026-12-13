"""Lot 3 : données de la LoRA (data/lora/train.jsonl : 150 exemples, data/lora/test.jsonl : 30).

    python scripts/lot3_lora_donnees.py              écrit train.jsonl et test.jsonl
    python scripts/lot3_lora_donnees.py --relecture  écrit aussi data/lora/relecture.md (30 exemples à relire)

Un exemple (format `messages` du kit) : consigne système, question en français + 3 sources [toolz.xxx#0], réponse
JSON {"reponse", "symboles", "code"}. Les fiches ci-dessous (questions, réponses, codes) ont été écrites par Claude ;
30 exemples sont relus par A (data/lora/relecture.md).

  - Chaque symbole donne 3 exemples : besoin sans le nom de la fonction, question avec le nom, question de détail.
  - Découpage PAR SYMBOLE : les 9 symboles du test ne sont jamais la cible ni une source d'un exemple d'entraînement.
  - 12 + 3 exemples portent sur une fonction inventée : la réponse le dit et donne la vraie fonction.
  - Le commentaire « # ... » à la fin du code est la sortie réelle, obtenue en exécutant le code.
Le script vérifie : symboles existants (import), code exécutable, aucune question commune entre train et test, ni
avec data/questions.jsonl (égalité ou ressemblance > 0,85).
"""
import argparse
import contextlib
import difflib
import io
import json
import os
import random
import re
import sys

import toolz
import toolz.curried

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc import corpus  # noqa: E402

DOSSIER = os.path.join(RACINE, "data", "lora")
GRAINE = 0
MAX_SOURCE = 600
SYSTEME = ("Tu réponds aux questions sur la bibliothèque Python toolz 1.2.0 à partir des sources fournies. Réponds "
           "uniquement par un objet JSON avec les clés \"reponse\" (texte en français qui cite ses sources entre "
           "crochets), \"symboles\" (liste des noms toolz utilisés) et \"code\" (exemple Python exécutable).")

# symbole : (besoin, question avec le nom, réponse 1, code 1, question de détail, réponse 2, code 2)
# Dans un code, la dernière ligne est une expression : le script la met dans print(...) et note sa sortie.
TRAIN = {
"remove": ("Je veux écarter d'une liste les nombres pairs et garder les autres, comment faire ?",
  "À quoi sert toolz.remove ?",
  "toolz.remove(predicate, seq) renvoie les éléments pour lesquels le prédicat est faux : c'est l'inverse de filter.",
  "list(toolz.remove(lambda x: x % 2 == 0, [1, 2, 3, 4]))",
  "Est-ce que toolz.remove renvoie une liste ?",
  "Non, toolz.remove renvoie un itérateur ; il faut l'entourer de list(...) pour obtenir une liste.",
  "mots = ['a', '', 'b']\nlist(toolz.remove(lambda m: m == '', mots))"),
"accumulate": ("Comment obtenir les sommes cumulées d'une liste de ventes ?",
  "Comment utiliser toolz.accumulate avec une addition ?",
  "toolz.accumulate(binop, seq) applique une fonction à deux arguments de proche en proche et produit tous les résultats intermédiaires.",
  "from operator import add\nlist(toolz.accumulate(add, [10, 20, 5]))",
  "toolz.accumulate accepte-t-elle une autre opération que l'addition ?",
  "Oui, toute fonction à deux arguments convient, par exemple mul pour un produit cumulé.",
  "from operator import mul\nlist(toolz.accumulate(mul, [1, 2, 3, 4]))"),
"groupby": ("Comment ranger des mots dans un dictionnaire selon leur première lettre ?",
  "Comment fonctionne toolz.groupby ?",
  "toolz.groupby(key, seq) renvoie un dictionnaire qui associe à chaque valeur de key la liste des éléments correspondants.",
  "toolz.groupby(lambda m: m[0], ['ane', 'bus', 'arc'])",
  "Peut-on passer un nom de champ à toolz.groupby au lieu d'une fonction ?",
  "Oui, une clé qui n'est pas une fonction sert à indexer chaque élément, par exemple 'genre' pour une liste de dictionnaires.",
  "gens = [{'nom': 'Ana', 'genre': 'F'}, {'nom': 'Bob', 'genre': 'M'}]\ntoolz.groupby('genre', gens)"),
"merge_sorted": ("J'ai deux listes déjà triées, comment les fusionner en gardant l'ordre ?",
  "Que fait toolz.merge_sorted ?",
  "toolz.merge_sorted(*seqs) fusionne des collections déjà triées en une seule séquence triée.",
  "list(toolz.merge_sorted([1, 3, 5], [2, 4]))",
  "Peut-on choisir le critère de tri dans toolz.merge_sorted ?",
  "Oui, avec le paramètre key, une fonction appliquée à chaque élément ; chaque entrée doit déjà être triée selon ce critère.",
  "list(toolz.merge_sorted(['a', 'ccc'], ['bb'], key=len))"),
"unique": ("Comment retirer les doublons d'une liste sans changer l'ordre ?",
  "Comment utiliser toolz.unique ?",
  "toolz.unique(seq) garde la première occurrence de chaque élément, dans l'ordre d'apparition.",
  "list(toolz.unique([3, 1, 3, 2, 1]))",
  "Avec toolz.unique, comment ne garder qu'un mot par longueur ?",
  "On passe key=len : l'unicité est alors jugée sur la longueur, et le premier mot de chaque longueur est gardé.",
  "list(toolz.unique(['cat', 'mouse', 'dog'], key=len))"),
"isdistinct": ("Comment vérifier qu'une liste d'identifiants ne contient aucun doublon ?",
  "Que renvoie toolz.isdistinct ?",
  "toolz.isdistinct(seq) renvoie True si toutes les valeurs sont différentes, False sinon.",
  "toolz.isdistinct([101, 102, 103])",
  "toolz.isdistinct fonctionne-t-elle sur une chaîne de caractères ?",
  "Oui, une chaîne est une séquence de caractères : le résultat est False dès qu'une lettre est répétée.",
  "toolz.isdistinct('Hello')"),
"take": ("Comment garder seulement les 3 premiers éléments d'un itérable ?",
  "Comment utiliser toolz.take ?",
  "toolz.take(n, seq) renvoie un itérateur sur les n premiers éléments de la séquence.",
  "list(toolz.take(3, [10, 20, 30, 40, 50]))",
  "toolz.take peut-elle lire un générateur infini ?",
  "Oui, elle est paresseuse et s'arrête après n éléments, donc elle convient à une séquence infinie.",
  "import itertools\nlist(toolz.take(4, itertools.count(1)))"),
"drop": ("Comment sauter les 2 premières lignes d'un fichier déjà chargé en liste ?",
  "Quel est le rôle de toolz.drop ?",
  "toolz.drop(n, seq) renvoie la suite de la séquence après les n premiers éléments.",
  "list(toolz.drop(2, ['titre', 'date', 'l1', 'l2']))",
  "Quelle est la fonction complémentaire de toolz.drop ?",
  "C'est toolz.take : take garde les n premiers éléments, drop garde tous les autres.",
  "data = [1, 2, 3, 4]\n(list(toolz.take(1, data)), list(toolz.drop(1, data)))"),
"take_nth": ("Comment ne garder qu'une mesure sur trois dans une série ?",
  "Que fait toolz.take_nth ?",
  "toolz.take_nth(n, seq) renvoie un élément sur n, en commençant par le premier.",
  "list(toolz.take_nth(3, [0, 1, 2, 3, 4, 5, 6]))",
  "Le premier élément est-il gardé par toolz.take_nth ?",
  "Oui, le premier élément est toujours gardé, puis un élément sur n.",
  "list(toolz.take_nth(2, ['a', 'b', 'c', 'd']))"),
"first": ("Comment récupérer l'élément de tête d'un itérable ?",
  "À quoi sert toolz.first ?",
  "toolz.first(seq) renvoie le premier élément de la séquence.",
  "toolz.first(['rouge', 'vert', 'bleu'])",
  "toolz.first marche-t-elle sur un générateur, qui n'accepte pas l'indice [0] ?",
  "Oui, toolz.first accepte tout itérable, y compris un générateur.",
  "carres = (x * x for x in range(3, 6))\ntoolz.first(carres)"),
"nth": ("Comment lire le troisième élément d'un itérable qui n'est pas une liste ?",
  "Comment utiliser toolz.nth ?",
  "toolz.nth(n, seq) renvoie l'élément d'indice n, en comptant à partir de 0.",
  "toolz.nth(2, iter('ABCD'))",
  "Les indices de toolz.nth commencent-ils à 0 ou à 1 ?",
  "Ils commencent à 0 : toolz.nth(1, 'ABC') renvoie le deuxième élément.",
  "toolz.nth(1, 'ABC')"),
"last": ("Comment obtenir l'élément final d'une séquence ?",
  "Que renvoie toolz.last ?",
  "toolz.last(seq) renvoie le dernier élément de la séquence.",
  "toolz.last([4, 8, 15])",
  "Peut-on appliquer toolz.last à une chaîne ?",
  "Oui, on obtient alors son dernier caractère.",
  "toolz.last('ABC')"),
"get": ("Comment lire plusieurs clés d'un dictionnaire en un seul appel ?",
  "Comment demander plusieurs éléments à toolz.get ?",
  "On passe une liste d'indices ou de clés à toolz.get : elle renvoie un tuple des valeurs correspondantes.",
  "toolz.get(['a', 'c'], {'a': 1, 'b': 2, 'c': 3})",
  "Que se passe-t-il dans toolz.get si une clé manque et qu'on fournit une valeur par défaut ?",
  "La valeur par défaut, donnée en troisième argument, remplace la valeur manquante.",
  "toolz.get(['Alice', 'Dennis'], {'Alice': '555-1234'}, None)"),
"concat": ("Comment mettre bout à bout toutes les sous-listes d'une liste ?",
  "Que fait toolz.concat ?",
  "toolz.concat(seqs) enchaîne les itérables contenus dans seqs en une seule séquence.",
  "list(toolz.concat([[1, 2], [], [3]]))",
  "toolz.concat aplatit-elle aussi les listes imbriquées plus profondément ?",
  "Non, elle n'enlève qu'un seul niveau d'imbrication.",
  "list(toolz.concat([[1, [2, 3]], [4]]))"),
"concatv": ("J'ai trois listes dans trois variables, comment les enchaîner sans créer de liste de listes ?",
  "Comment appeler toolz.concatv ?",
  "toolz.concatv(*seqs) est la version variadique de concat : on passe les séquences comme arguments séparés.",
  "a, b, c = [1], [2, 3], [4]\nlist(toolz.concatv(a, b, c))",
  "toolz.concatv accepte-t-elle des types de séquences différents ?",
  "Oui, tout itérable convient : liste, tuple ou chaîne.",
  "list(toolz.concatv([1], (2, 3), 'ab'))"),
"mapcat": ("Comment découper plusieurs phrases en mots et tout réunir dans une seule liste ?",
  "À quoi sert toolz.mapcat ?",
  "toolz.mapcat(func, seqs) applique func à chaque séquence, puis concatène les résultats.",
  "list(toolz.mapcat(str.split, ['un deux', 'trois']))",
  "toolz.mapcat est-elle équivalente à un map suivi d'une concaténation ?",
  "Oui, mapcat réunit les deux étapes : le résultat est une seule séquence, et non une liste de listes.",
  "list(toolz.mapcat(lambda s: [x + 1 for x in s], [[1, 2], [3]]))"),
"cons": ("Comment ajouter un élément au début d'un itérable sans le convertir en liste ?",
  "Que fait toolz.cons ?",
  "toolz.cons(el, seq) renvoie une séquence qui commence par el, puis continue avec seq.",
  "list(toolz.cons(1, [2, 3]))",
  "toolz.cons modifie-t-elle la liste passée en argument ?",
  "Non, elle renvoie un nouvel itérateur ; la liste d'origine reste intacte.",
  "data = [2, 3]\n(list(toolz.cons(1, data)), data)"),
"interpose": ("Comment insérer un 0 entre chaque paire d'éléments d'une liste ?",
  "Comment utiliser toolz.interpose ?",
  "toolz.interpose(el, seq) place el entre chaque paire d'éléments consécutifs de seq.",
  "list(toolz.interpose(0, [1, 2, 3]))",
  "toolz.interpose ajoute-t-elle le séparateur à la fin ?",
  "Non, le séparateur n'apparaît qu'entre les éléments, jamais au début ni à la fin.",
  "list(toolz.interpose('-', ['a', 'b']))"),
"reduceby": ("Comment calculer la somme des nombres pairs et celle des impairs en un seul passage ?",
  "Que fait toolz.reduceby ?",
  "toolz.reduceby(key, binop, seq) regroupe les éléments par clé et réduit chaque groupe au fur et à mesure.",
  "from operator import add\ntoolz.reduceby(lambda x: x % 2 == 0, add, [1, 2, 3, 4, 5])",
  "À quoi sert l'argument init de toolz.reduceby ?",
  "init donne la valeur de départ de chaque groupe ; il est utile quand le résultat n'a pas le même type que les éléments.",
  "toolz.reduceby(len, lambda n, mot: n + 1, ['un', 'de', 'six'], 0)"),
"iterate": ("Comment produire les puissances de 2 en doublant sans cesse un nombre ?",
  "Comment marche toolz.iterate ?",
  "toolz.iterate(func, x) produit x, func(x), func(func(x)), et ainsi de suite, sans fin.",
  "list(toolz.take(5, toolz.iterate(lambda x: 2 * x, 1)))",
  "Comment arrêter la séquence renvoyée par toolz.iterate ?",
  "Elle est infinie : on en prend une partie, par exemple avec toolz.take.",
  "list(toolz.take(3, toolz.iterate(lambda x: x + 10, 0)))"),
"partition": ("Comment grouper une liste de coordonnées à plat en couples (x, y) ?",
  "Que fait toolz.partition ?",
  "toolz.partition(n, seq) découpe la séquence en tuples de longueur n.",
  "list(toolz.partition(2, [0, 1, 5, 6]))",
  "Que devient le reste dans toolz.partition si on donne pad=0 ?",
  "Le dernier tuple est complété avec 0 jusqu'à la longueur n, au lieu d'être supprimé.",
  "list(toolz.partition(3, [1, 2, 3, 4], pad=0))"),
"partition_all": ("Comment envoyer des enregistrements par lots de 3 sans perdre les derniers ?",
  "Comment utiliser toolz.partition_all ?",
  "toolz.partition_all(n, seq) découpe en tuples de longueur n au plus ; le dernier peut être plus court.",
  "list(toolz.partition_all(3, ['a', 'b', 'c', 'd']))",
  "toolz.partition_all complète-t-elle le dernier tuple ?",
  "Non, elle n'ajoute aucune valeur : le dernier tuple contient seulement les éléments restants.",
  "list(toolz.partition_all(2, [1, 2, 3]))"),
"count": ("Comment connaître le nombre d'éléments d'un générateur, qui n'a pas de len ?",
  "À quoi sert toolz.count ?",
  "toolz.count(seq) compte les éléments en parcourant la séquence, même si elle n'a pas de longueur définie.",
  "toolz.count(x for x in range(10) if x % 3 == 0)",
  "toolz.count vide-t-elle le générateur qu'on lui passe ?",
  "Oui, elle parcourt tout le générateur : il ne reste ensuite plus rien à lire.",
  "gen = iter([1, 2, 3])\n(toolz.count(gen), list(gen))"),
"join": ("Comment associer deux listes de couples qui partagent un même identifiant ?",
  "Comment appeler toolz.join ?",
  "toolz.join(leftkey, leftseq, rightkey, rightseq) associe les éléments des deux séquences dont les clés sont égales.",
  "noms = [(1, 'Ana'), (2, 'Bob')]\nvilles = [(1, 'Brest'), (2, 'Paris')]\nlist(toolz.join(0, noms, 0, villes))",
  "Laquelle des deux séquences de toolz.join est gardée en mémoire ?",
  "La séquence de gauche est entièrement chargée en mémoire ; celle de droite est lue au fur et à mesure et peut être très grande.",
  "petite = [('fr', 'France')]\ngrande = iter([('Brest', 'fr'), ('Rome', 'it')])\nlist(toolz.join(0, petite, 1, grande))"),
"diff": ("Comment repérer les positions où deux listes ne contiennent pas la même valeur ?",
  "Que renvoie toolz.diff ?",
  "toolz.diff(*seqs) compare les séquences position par position et renvoie les tuples d'éléments différents, mais pas leurs positions ; pour obtenir les positions, on peut utiliser enumerate et zip.",
  "a, b = [1, 2, 3], [1, 5, 3]\n(list(toolz.diff(a, b)), [i for i, (x, y) in enumerate(zip(a, b)) if x != y])",
  "Comment comparer sans tenir compte des majuscules avec toolz.diff ?",
  "On passe key=str.lower : la comparaison se fait sur le texte en minuscules, mais les valeurs d'origine sont renvoyées.",
  "list(toolz.diff(['Ana', 'Bob'], ['ana', 'Eve'], key=str.lower))"),
"topk": ("Comment trouver les deux meilleurs scores d'une longue liste ?",
  "Comment utiliser toolz.topk ?",
  "toolz.topk(k, seq) renvoie un tuple des k plus grands éléments, du plus grand au plus petit.",
  "toolz.topk(2, [12, 45, 7, 30])",
  "Comment obtenir les deux mots les plus longs avec toolz.topk ?",
  "On ajoute key=len pour classer les mots selon leur longueur.",
  "toolz.topk(2, ['Alice', 'Bob', 'Charlie'], key=len)"),
"peek": ("Comment regarder le prochain élément d'un itérateur sans le consommer ?",
  "Que renvoie toolz.peek ?",
  "toolz.peek(seq) renvoie un couple : le premier élément et un itérable équivalent à la séquence complète.",
  "tete, flux = toolz.peek(iter([7, 8, 9]))\n(tete, list(flux))",
  "Après toolz.peek, quel itérable faut-il continuer à utiliser ?",
  "Il faut utiliser le second élément renvoyé, car l'itérateur d'origine a déjà avancé d'un élément.",
  "tete, suite = toolz.peek(iter('ab'))\nlist(suite)"),
"thread_first": ("Comment enchaîner des appels en plaçant le résultat comme premier argument à chaque étape ?",
  "Comment écrire un appel à toolz.thread_first ?",
  "toolz.thread_first(val, *forms) fait passer val à travers les étapes ; dans un tuple (func, arg), la valeur est placée en premier argument.",
  "toolz.thread_first(2, (pow, 5), str)",
  "Dans toolz.thread_first, que signifie une étape écrite (pow, 2) ?",
  "La valeur courante x est placée en premier : l'étape calcule pow(x, 2).",
  "toolz.thread_first(3, (pow, 2))"),
"compose": ("Comment fabriquer une seule fonction qui met un texte en minuscules après avoir enlevé les espaces ?",
  "Comment combiner deux fonctions avec toolz.compose ?",
  "toolz.compose(*funcs) renvoie une fonction qui applique les fonctions de droite à gauche.",
  "nettoyer = toolz.compose(str.lower, str.strip)\nnettoyer('  Bonjour ')",
  "Dans toolz.compose(str, f), laquelle des deux fonctions est appelée d'abord ?",
  "C'est f, la plus à droite ; str est ensuite appliquée à son résultat.",
  "toolz.compose(str, lambda x: x + 1)(3)"),
"compose_left": ("Comment créer une fonction qui applique plusieurs étapes dans l'ordre où je les écris ?",
  "Que fait toolz.compose_left ?",
  "toolz.compose_left(*funcs) renvoie une fonction qui applique les fonctions de gauche à droite.",
  "etapes = toolz.compose_left(str.strip, str.upper)\netapes(' ok ')",
  "Quelle différence d'ordre y a-t-il entre toolz.compose_left et toolz.compose ?",
  "compose_left applique la fonction de gauche en premier, compose applique celle de droite en premier.",
  "f, g = (lambda x: x + 1), (lambda x: x * 10)\n(toolz.compose_left(f, g)(1), toolz.compose(f, g)(1))"),
"pipe": ("Comment faire passer une valeur à travers une suite de transformations ?",
  "Comment utiliser toolz.pipe ?",
  "toolz.pipe(data, *funcs) applique les fonctions l'une après l'autre, de gauche à droite, à partir de data.",
  "toolz.pipe('  3 ', str.strip, int, lambda x: x * 2)",
  "toolz.pipe renvoie-t-elle une fonction ou un résultat ?",
  "Un résultat : toolz.pipe applique tout de suite les fonctions à la donnée, alors que compose renvoie une fonction.",
  "toolz.pipe([3, 1, 2], sorted, tuple)"),
"complement": ("J'ai une fonction est_pair, comment en tirer une fonction est_impair ?",
  "À quoi sert toolz.complement ?",
  "toolz.complement(func) transforme un prédicat en son contraire logique.",
  "est_pair = lambda n: n % 2 == 0\nest_impair = toolz.complement(est_pair)\nest_impair(3)",
  "Peut-on utiliser toolz.complement avec filter ?",
  "Oui, elle renvoie une fonction : filter garde alors les éléments qui ne vérifient pas le prédicat d'origine.",
  "list(filter(toolz.complement(str.isdigit), ['a', '1', 'b']))"),
"do": ("Comment afficher une valeur au milieu d'un calcul sans changer le résultat ?",
  "Que renvoie toolz.do ?",
  "toolz.do(func, x) exécute func(x) pour son effet, puis renvoie x sans changement.",
  "journal = []\n(toolz.do(journal.append, 5), journal)",
  "Le résultat de la fonction passée à toolz.do est-il gardé ?",
  "Non, il est ignoré : toolz.do renvoie toujours x.",
  "toolz.do(lambda x: x * 100, 7)"),
"curry": ("Comment fixer le premier argument d'une fonction et fournir le second plus tard ?",
  "Que fait toolz.curry ?",
  "toolz.curry transforme une fonction pour qu'on puisse lui donner ses arguments en plusieurs fois.",
  "mul = toolz.curry(lambda x, y: x * y)\ndouble = mul(2)\ndouble(10)",
  "Peut-on encore appeler une fonction passée par toolz.curry avec tous ses arguments ?",
  "Oui, avec tous les arguments elle s'exécute normalement et renvoie son résultat.",
  "@toolz.curry\ndef add(x, y):\n    return x + y\nadd(1, 2)"),
"merge": ("Comment réunir des réglages par défaut et des réglages utilisateur dans un seul dictionnaire ?",
  "Comment utiliser toolz.merge ?",
  "toolz.merge(*dicts) fusionne des dictionnaires ; si une clé est répétée, le dernier dictionnaire l'emporte.",
  "defauts = {'langue': 'en', 'taille': 10}\ntoolz.merge(defauts, {'langue': 'fr'})",
  "toolz.merge modifie-t-elle le premier dictionnaire ?",
  "Non, elle renvoie un nouveau dictionnaire et laisse les dictionnaires d'entrée intacts.",
  "d = {'a': 1}\n(toolz.merge(d, {'b': 2}), d)"),
"merge_with": ("Comment additionner les stocks de deux magasins décrits par deux dictionnaires ?",
  "Comment marche toolz.merge_with ?",
  "toolz.merge_with(func, *dicts) fusionne les dictionnaires et applique func à la liste des valeurs de chaque clé.",
  "toolz.merge_with(sum, {'vis': 3, 'clou': 5}, {'vis': 4})",
  "Que reçoit la fonction passée à toolz.merge_with ?",
  "Elle reçoit une liste de toutes les valeurs de la clé, même s'il n'y en a qu'une.",
  "toolz.merge_with(list, {'a': 1}, {'a': 2, 'b': 3})"),
"keymap": ("Comment mettre en minuscules toutes les clés d'un dictionnaire ?",
  "Que fait toolz.keymap ?",
  "toolz.keymap(func, d) renvoie un nouveau dictionnaire où func a été appliquée à chaque clé.",
  "toolz.keymap(str.lower, {'Nom': 'Ana', 'AGE': 30})",
  "toolz.keymap change-t-elle les valeurs du dictionnaire ?",
  "Non, seules les clés sont transformées ; les valeurs restent identiques.",
  "toolz.keymap(str, {1: 'un', 2: 'deux'})"),
"itemmap": ("Comment échanger les clés et les valeurs d'un dictionnaire ?",
  "Comment utiliser toolz.itemmap ?",
  "toolz.itemmap(func, d) applique func à chaque couple (clé, valeur) ; func doit renvoyer un nouveau couple.",
  "toolz.itemmap(reversed, {'Alice': 10, 'Bob': 20})",
  "Quel argument reçoit la fonction donnée à toolz.itemmap ?",
  "Elle reçoit un seul argument, le tuple (clé, valeur), et doit renvoyer un couple.",
  "toolz.itemmap(lambda kv: (kv[0].upper(), kv[1] + 1), {'a': 1})"),
"valfilter": ("Comment ne garder que les produits dont le prix dépasse 10 dans un dictionnaire ?",
  "À quoi sert toolz.valfilter ?",
  "toolz.valfilter(predicate, d) garde les entrées dont la valeur vérifie le prédicat.",
  "toolz.valfilter(lambda prix: prix > 10, {'stylo': 2, 'sac': 35})",
  "Le prédicat de toolz.valfilter voit-il la clé ?",
  "Non, il reçoit seulement la valeur de chaque entrée.",
  "toolz.valfilter(bool, {'a': 0, 'b': 1})"),
"keyfilter": ("Comment garder uniquement les clés qui commencent par 'user_' dans un dictionnaire ?",
  "Que fait toolz.keyfilter ?",
  "toolz.keyfilter(predicate, d) garde les entrées dont la clé vérifie le prédicat.",
  "toolz.keyfilter(lambda k: k.startswith('user_'), {'user_id': 1, 'date': 2})",
  "toolz.keyfilter renvoie-t-elle une liste de clés ?",
  "Non, elle renvoie un dictionnaire avec les clés gardées et leurs valeurs.",
  "toolz.keyfilter(lambda k: k % 2 == 0, {1: 'a', 2: 'b', 4: 'c'})"),
"itemfilter": ("Comment filtrer un dictionnaire avec une condition qui porte à la fois sur la clé et sur la valeur ?",
  "Comment utiliser toolz.itemfilter ?",
  "toolz.itemfilter(predicate, d) garde les entrées dont le couple (clé, valeur) vérifie le prédicat.",
  "toolz.itemfilter(lambda kv: kv[0] % 2 == 0 and kv[1] < 4, {1: 2, 2: 3, 3: 4, 4: 5})",
  "Sous quelle forme toolz.itemfilter passe-t-elle les données au prédicat ?",
  "Sous la forme d'un seul tuple (clé, valeur).",
  "toolz.itemfilter(lambda kv: kv[0] == kv[1], {'a': 'a', 'b': 'c'})"),
"dissoc": ("Comment obtenir une copie d'un dictionnaire sans la clé 'mot_de_passe' ?",
  "Que fait toolz.dissoc ?",
  "toolz.dissoc(d, *keys) renvoie un nouveau dictionnaire sans les clés indiquées.",
  "toolz.dissoc({'login': 'ana', 'mot_de_passe': 'x'}, 'mot_de_passe')",
  "Peut-on retirer plusieurs clés en un seul appel à toolz.dissoc ?",
  "Oui, on les passe comme arguments séparés après le dictionnaire.",
  "toolz.dissoc({'x': 1, 'y': 2, 'z': 3}, 'x', 'z')"),
"assoc_in": ("Comment changer une valeur au fond de dictionnaires imbriqués en gardant l'original ?",
  "Comment appeler toolz.assoc_in ?",
  "toolz.assoc_in(d, keys, value) renvoie un nouveau dictionnaire où la valeur au bout du chemin keys est remplacée.",
  "conf = {'ecran': {'largeur': 80}}\ntoolz.assoc_in(conf, ['ecran', 'largeur'], 120)",
  "Que fait toolz.assoc_in si le chemin n'existe pas encore ?",
  "Elle crée les dictionnaires intermédiaires manquants.",
  "toolz.assoc_in({}, ['a', 'b'], 1)"),
"update_in": ("Comment ajouter 1 à un compteur rangé dans un dictionnaire imbriqué ?",
  "Comment utiliser toolz.update_in ?",
  "toolz.update_in(d, keys, func) renvoie un nouveau dictionnaire où func a été appliquée à la valeur au bout du chemin keys.",
  "toolz.update_in({'stats': {'vues': 9}}, ['stats', 'vues'], lambda n: n + 1)",
  "À quoi sert l'argument default de toolz.update_in ?",
  "Si le chemin n'existe pas, func est appliquée à default, et les niveaux manquants sont créés.",
  "toolz.update_in({}, ['vues'], lambda n: n + 1, default=0)"),
"get_in": ("Comment lire une valeur imbriquée sans erreur quand une clé manque ?",
  "Comment utiliser toolz.get_in avec une valeur de repli ?",
  "toolz.get_in(keys, coll, default) suit le chemin keys et renvoie default si une étape manque.",
  "toolz.get_in(['achat', 'total'], {'achat': {}}, 0)",
  "toolz.get_in sait-elle traverser une liste aussi bien qu'un dictionnaire ?",
  "Oui, le chemin peut mélanger des clés de dictionnaire et des indices de liste.",
  "toolz.get_in(['items', 1], {'items': ['pomme', 'orange']})"),
"countby": ("Comment compter combien de nombres sont pairs et combien sont impairs ?",
  "Que renvoie toolz.countby ?",
  "toolz.countby(key, seq) renvoie un dictionnaire qui donne le nombre d'éléments pour chaque valeur de key.",
  "toolz.countby(lambda x: x % 2 == 0, [1, 2, 3])",
  "Comment compter des mots par longueur avec toolz.countby ?",
  "On passe len comme fonction clé.",
  "toolz.countby(len, ['cat', 'mouse', 'dog'])"),
}
TEST = {
"pluck": ("Comment extraire seulement le nom de chaque dictionnaire d'une liste ?",
  "Comment utiliser toolz.pluck ?",
  "toolz.pluck(ind, seqs) renvoie l'élément ind de chaque élément de la séquence.",
  "list(toolz.pluck('nom', [{'id': 1, 'nom': 'Ana'}, {'id': 2, 'nom': 'Bob'}]))",
  "Peut-on demander deux champs à la fois à toolz.pluck ?",
  "Oui, avec une liste d'indices : chaque résultat est alors un tuple.",
  "list(toolz.pluck([0, 1], [[1, 2, 3], [4, 5, 7]]))"),
"sliding_window": ("Comment parcourir toutes les paires d'éléments voisins d'une liste ?",
  "Que produit toolz.sliding_window ?",
  "toolz.sliding_window(n, seq) produit les tuples de n éléments consécutifs, qui se chevauchent.",
  "list(toolz.sliding_window(2, [1, 2, 3, 4]))",
  "Comment calculer une moyenne glissante sur 2 valeurs avec toolz.sliding_window ?",
  "On calcule la moyenne de chaque fenêtre de 2 éléments.",
  "[sum(f) / 2 for f in toolz.sliding_window(2, [1, 2, 3, 4])]"),
"valmap": ("Comment appliquer une remise à tous les prix d'un dictionnaire ?",
  "Que fait toolz.valmap ?",
  "toolz.valmap(func, d) renvoie un nouveau dictionnaire où func a été appliquée à chaque valeur.",
  "toolz.valmap(lambda prix: prix - 1, {'stylo': 2, 'sac': 35})",
  "Comment obtenir le total de chaque liste rangée dans un dictionnaire avec toolz.valmap ?",
  "On passe sum : elle est appliquée à chaque valeur, et les clés ne changent pas.",
  "toolz.valmap(sum, {'Alice': [20, 15], 'Bob': [10]})"),
"frequencies": ("Comment savoir combien de fois chaque animal apparaît dans une liste ?",
  "À quoi sert toolz.frequencies ?",
  "toolz.frequencies(seq) renvoie un dictionnaire qui donne le nombre d'occurrences de chaque valeur.",
  "toolz.frequencies(['chat', 'chien', 'chat'])",
  "toolz.frequencies peut-elle compter les lettres d'un mot ?",
  "Oui, une chaîne est une séquence de caractères.",
  "toolz.frequencies('elle')"),
"interleave": ("Comment alterner les éléments de deux listes ?",
  "Comment appeler toolz.interleave ?",
  "toolz.interleave(seqs) prend une séquence de séquences et alterne leurs éléments.",
  "list(toolz.interleave([[1, 2], [3, 4]]))",
  "Que fait toolz.interleave quand une séquence est plus courte que l'autre ?",
  "Elle continue avec les séquences qui ont encore des éléments, sans erreur.",
  "''.join(toolz.interleave(('ABC', 'XY')))"),
"juxt": ("Comment calculer le minimum et le maximum d'une liste avec une seule fonction ?",
  "Que renvoie toolz.juxt ?",
  "toolz.juxt(*funcs) crée une fonction qui appelle toutes les fonctions sur le même argument et renvoie un tuple des résultats.",
  "bornes = toolz.juxt(min, max)\nbornes([4, 9, 1])",
  "Peut-on passer une liste de fonctions à toolz.juxt ?",
  "Oui, toolz.juxt accepte aussi une liste de fonctions comme unique argument.",
  "toolz.juxt([lambda x: x + 1, lambda x: x * 2])(10)"),
"assoc": ("Comment ajouter une clé à un dictionnaire sans modifier l'original ?",
  "Que fait toolz.assoc ?",
  "toolz.assoc(d, key, value) renvoie un nouveau dictionnaire avec la clé ajoutée ou remplacée.",
  "d = {'x': 1}\n(toolz.assoc(d, 'y', 3), d)",
  "Que se passe-t-il si la clé existe déjà dans toolz.assoc ?",
  "Sa valeur est remplacée dans le nouveau dictionnaire ; l'original ne change pas.",
  "toolz.assoc({'x': 1}, 'x', 2)"),
"tail": ("Comment garder les 2 dernières valeurs d'une série de mesures ?",
  "Comment utiliser toolz.tail ?",
  "toolz.tail(n, seq) renvoie les n derniers éléments de la séquence.",
  "toolz.tail(2, [10, 20, 30, 40, 50])",
  "toolz.tail accepte-t-elle un itérateur ?",
  "Oui, elle le parcourt en entier et garde les n derniers éléments.",
  "toolz.tail(2, iter([1, 2, 3]))"),
"partitionby": ("Comment découper une série de nombres à chaque changement de signe ?",
  "Que fait toolz.partitionby ?",
  "toolz.partitionby(func, seq) coupe la séquence à chaque fois que la valeur de func change.",
  "list(toolz.partitionby(lambda x: x > 0, [1, 2, -1, -3, 5]))",
  "toolz.partitionby réunit-elle des éléments de même clé qui ne se suivent pas ?",
  "Non, seuls les éléments consécutifs sont réunis ; une même clé peut donc donner plusieurs groupes.",
  "list(toolz.partitionby(len, ['a', 'b', 'cc', 'd']))"),
}
# (nom inventé, question, vraie fonction, ce qu'elle fait, code)
INVENTES_TRAIN = [
("flatmap", "Comment utiliser toolz.flatmap pour découper des phrases en mots ?", "mapcat",
 "applique une fonction à chaque séquence et concatène les résultats", "list(toolz.mapcat(str.split, ['a b', 'c']))"),
("filter_keys", "Que fait toolz.filter_keys ?", "keyfilter",
 "filtre un dictionnaire selon ses clés", "toolz.keyfilter(str.isupper, {'A': 1, 'b': 2})"),
("count_by", "Comment compter par catégorie avec toolz.count_by ?", "countby",
 "compte les éléments selon une fonction clé", "toolz.countby(len, ['a', 'bb', 'c'])"),
("group_by", "Quels arguments prend toolz.group_by ?", "groupby",
 "regroupe les éléments selon une fonction clé", "toolz.groupby(len, ['a', 'bb', 'c'])"),
("get_nested", "Comment lire une valeur profonde avec toolz.get_nested ?", "get_in",
 "suit un chemin de clés dans une structure imbriquée", "toolz.get_in(['a', 'b'], {'a': {'b': 1}})"),
("set_in", "Comment modifier un dictionnaire imbriqué avec toolz.set_in ?", "assoc_in",
 "renvoie une copie avec la valeur du chemin remplacée", "toolz.assoc_in({'a': {'b': 1}}, ['a', 'b'], 2)"),
("intersperse", "Comment insérer un séparateur avec toolz.intersperse ?", "interpose",
 "insère un élément entre chaque paire d'éléments", "list(toolz.interpose(0, [1, 2]))"),
("nlargest", "Comment obtenir les 2 plus grandes valeurs avec toolz.nlargest ?", "topk",
 "renvoie les k plus grands éléments", "toolz.topk(2, [4, 9, 1])"),
("map_keys", "À quoi sert toolz.map_keys ?", "keymap",
 "applique une fonction aux clés d'un dictionnaire", "toolz.keymap(str.upper, {'a': 1})"),
("skip", "Comment ignorer le premier élément avec toolz.skip ?", "drop",
 "renvoie la séquence sans ses n premiers éléments", "list(toolz.drop(1, [1, 2, 3]))"),
("head", "Comment prendre les 2 premiers éléments avec toolz.head ?", "take",
 "renvoie les n premiers éléments", "list(toolz.take(2, [1, 2, 3]))"),
("prepend", "Comment ajouter un élément au début avec toolz.prepend ?", "cons",
 "ajoute un élément au début d'une séquence", "list(toolz.cons(0, [1, 2]))"),
]
INVENTES_TEST = [
("map_values", "Comment doubler toutes les valeurs d'un dictionnaire avec toolz.map_values ?", "valmap",
 "applique une fonction aux valeurs d'un dictionnaire", "toolz.valmap(lambda x: x * 2, {'a': 1})"),
("windowed", "Comment créer des fenêtres glissantes avec toolz.windowed ?", "sliding_window",
 "produit des fenêtres de n éléments consécutifs", "list(toolz.sliding_window(2, [1, 2, 3]))"),
("value_counts", "Que renvoie toolz.value_counts ?", "frequencies",
 "compte les occurrences de chaque valeur", "toolz.frequencies(['a', 'b', 'a'])"),
]
MODULES = [toolz, toolz.curried, toolz.itertoolz, toolz.dicttoolz, toolz.functoolz, toolz.recipes]


def finir_code(code):
    """import toolz + code, dernière expression dans print(...), suivie de sa sortie réelle en commentaire."""
    lignes = code.split("\n")
    lignes[-1] = f"print({lignes[-1]})"
    source = "\n".join(["import toolz", *lignes])
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        exec(source, {})
    sortie = tampon.getvalue().strip()
    assert sortie and "\n" not in sortie and "object at" not in sortie, (code, sortie)
    return f"{source}  # {sortie}"


def noms_toolz(texte):
    return list(dict.fromkeys(re.findall(r"toolz\.[a-z_]+", texte)))


def construire(fiches, inventes, nom):
    sources = {p["symbole"]: p for p in corpus.decouper_symbole(corpus.charger(), 1000) if p["id"].endswith("#0")}
    tirage = random.Random(f"{GRAINE}-{nom}")
    exemples = []

    def ajouter(question, reponse, code, sym):
        cible = f"toolz.{sym}"
        choix = [cible, *tirage.sample([f"toolz.{s}" for s in fiches if s != sym], 2)]
        tirage.shuffle(choix)
        blocs = []
        for s in choix:
            t = sources[s]["texte"]
            blocs.append(f"[{s}#0] " + (t if len(t) <= MAX_SOURCE else t[:MAX_SOURCE].rsplit("\n", 1)[0] + "\n[...]"))
        code = finir_code(code)
        symboles = noms_toolz(f"{cible} {code}")
        for s in symboles:
            assert hasattr(toolz, s.split(".")[1]), s
        contenu = json.dumps({"reponse": f"{reponse} [{cible}#0]", "symboles": symboles, "code": code},
                             ensure_ascii=False)
        exemples.append({"messages": [
            {"role": "system", "content": SYSTEME},
            {"role": "user", "content": f"Question : {question}\n\nSources :\n" + "\n\n".join(blocs)},
            {"role": "assistant", "content": contenu}]})

    for sym, (besoin, usage, r1, c1, detail, r2, c2) in fiches.items():
        ajouter(besoin, r1, c1, sym)
        ajouter(usage, r1, c1, sym)
        ajouter(detail, r2, c2, sym)
    for faux, question_, sym, effet, code in inventes:
        assert not any(hasattr(m, faux) for m in MODULES), faux
        ajouter(question_, f"La fonction toolz.{faux} n'existe pas dans toolz 1.2.0. La fonction à utiliser est "
                           f"toolz.{sym}, qui {effet}.", code, sym)
    tirage.shuffle(exemples)
    return exemples


def question(ex):
    return ex["messages"][1]["content"].split("\n")[0].removeprefix("Question : ")


def verifier(train, test):
    assert len(train) == 150 and len(test) == 30, (len(train), len(test))
    assert not set(TRAIN) & set(TEST)
    with open(os.path.join(RACINE, "data", "questions.jsonl"), encoding="utf-8") as f:
        evaluation = [json.loads(l)["question"] for l in f if l.strip()]
    toutes = [question(e) for e in train + test]
    assert len(set(toutes)) == 180, "question en double"
    pire = max((difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio(), a, b)
               for a in toutes for b in evaluation)
    print(f"180 questions distinctes ; ressemblance maximale avec data/questions.jsonl : {pire[0]:.2f}\n"
          f"  « {pire[1]} »\n  « {pire[2]} »")
    assert pire[0] <= 0.85


def relecture(train, test):
    """20 exemples d'entraînement + 10 de test, tirés avec la graine 0."""
    tirage = random.Random(GRAINE)
    choix = [("train", i, train[i]) for i in sorted(tirage.sample(range(150), 20))]
    choix += [("test", i, test[i]) for i in sorted(tirage.sample(range(30), 10))]
    md = ["# Relecture de 30 exemples LoRA par A (Noé)\n",
          "Pour chaque exemple : la réponse est-elle juste, claire, et le code répond-il à la question ? Écrire `OK` "
          "ou la correction après « Verdict : ». La fin `# ...` du code est sa sortie réelle.\n"]
    for n, (jeu, i, ex) in enumerate(choix, 1):
        r = json.loads(ex["messages"][2]["content"])
        md += [f"## {n}. {jeu}, ligne {i + 1}\n", f"**Question** : {question(ex)}\n", f"**Réponse** : {r['reponse']}\n",
               f"**Symboles** : {', '.join(r['symboles'])}\n", f"```python\n{r['code']}\n```\n", "Verdict : \n"]
    with open(os.path.join(DOSSIER, "relecture.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--relecture", action="store_true", help="(ré)écrit relecture.md : efface les verdicts !")
    a = ap.parse_args()
    train, test = construire(TRAIN, INVENTES_TRAIN, "train"), construire(TEST, INVENTES_TEST, "test")
    verifier(train, test)
    os.makedirs(DOSSIER, exist_ok=True)
    for nom, exemples in (("train", train), ("test", test)):
        with open(os.path.join(DOSSIER, nom + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
            for e in exemples:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
    if a.relecture:
        relecture(train, test)
    print(f"{len(train)} exemples d'entraînement ({len(TRAIN)} symboles), {len(test)} de test ({len(TEST)} symboles)")


if __name__ == "__main__":
    main()
