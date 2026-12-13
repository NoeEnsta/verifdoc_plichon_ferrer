# Relecture de 30 exemples LoRA par A (Noé)

Pour chaque exemple : la réponse est-elle juste, claire, et le code répond-il à la question ? Écrire `OK` ou la correction après « Verdict : ». La fin `# ...` du code est sa sortie réelle.

**Bilan (A, 13/12/2026)** : 30 exemples relus par A, 29 OK, 1 corrigé (n° 10). A a écrit le verdict du n° 10 et a déclaré les 29 autres corrects ; les « OK » ont été reportés par Claude à sa demande. Les exemples ci-dessous sont affichés tels qu'ils ont été relus, avant correction.

## 1. train, ligne 11

**Question** : toolz.merge modifie-t-elle le premier dictionnaire ?

**Réponse** : Non, elle renvoie un nouveau dictionnaire et laisse les dictionnaires d'entrée intacts. [toolz.merge#0]

**Symboles** : toolz.merge

```python
import toolz
d = {'a': 1}
print((toolz.merge(d, {'b': 2}), d))  # ({'a': 1, 'b': 2}, {'a': 1})
```

Verdict : OK

## 2. train, ligne 25

**Question** : Comment utiliser toolz.take ?

**Réponse** : toolz.take(n, seq) renvoie un itérateur sur les n premiers éléments de la séquence. [toolz.take#0]

**Symboles** : toolz.take

```python
import toolz
print(list(toolz.take(3, [10, 20, 30, 40, 50])))  # [10, 20, 30]
```

Verdict : OK

## 3. train, ligne 36

**Question** : toolz.pipe renvoie-t-elle une fonction ou un résultat ?

**Réponse** : Un résultat : toolz.pipe applique tout de suite les fonctions à la donnée, alors que compose renvoie une fonction. [toolz.pipe#0]

**Symboles** : toolz.pipe

```python
import toolz
print(toolz.pipe([3, 1, 2], sorted, tuple))  # (1, 2, 3)
```

Verdict : OK

## 4. train, ligne 38

**Question** : Comment obtenir une copie d'un dictionnaire sans la clé 'mot_de_passe' ?

**Réponse** : toolz.dissoc(d, *keys) renvoie un nouveau dictionnaire sans les clés indiquées. [toolz.dissoc#0]

**Symboles** : toolz.dissoc

```python
import toolz
print(toolz.dissoc({'login': 'ana', 'mot_de_passe': 'x'}, 'mot_de_passe'))  # {'login': 'ana'}
```

Verdict : OK

## 5. train, ligne 56

**Question** : Comment appeler toolz.join ?

**Réponse** : toolz.join(leftkey, leftseq, rightkey, rightseq) associe les éléments des deux séquences dont les clés sont égales. [toolz.join#0]

**Symboles** : toolz.join

```python
import toolz
noms = [(1, 'Ana'), (2, 'Bob')]
villes = [(1, 'Brest'), (2, 'Paris')]
print(list(toolz.join(0, noms, 0, villes)))  # [((1, 'Ana'), (1, 'Brest')), ((2, 'Bob'), (2, 'Paris'))]
```

Verdict : OK

## 6. train, ligne 65

**Question** : Comment retirer les doublons d'une liste sans changer l'ordre ?

**Réponse** : toolz.unique(seq) garde la première occurrence de chaque élément, dans l'ordre d'apparition. [toolz.unique#0]

**Symboles** : toolz.unique

```python
import toolz
print(list(toolz.unique([3, 1, 3, 2, 1])))  # [3, 1, 2]
```

Verdict : OK

## 7. train, ligne 67

**Question** : Comment calculer la somme des nombres pairs et celle des impairs en un seul passage ?

**Réponse** : toolz.reduceby(key, binop, seq) regroupe les éléments par clé et réduit chaque groupe au fur et à mesure. [toolz.reduceby#0]

**Symboles** : toolz.reduceby

```python
import toolz
from operator import add
print(toolz.reduceby(lambda x: x % 2 == 0, add, [1, 2, 3, 4, 5]))  # {False: 9, True: 6}
```

Verdict : OK

## 8. train, ligne 73

**Question** : Comment marche toolz.iterate ?

**Réponse** : toolz.iterate(func, x) produit x, func(x), func(func(x)), et ainsi de suite, sans fin. [toolz.iterate#0]

**Symboles** : toolz.iterate, toolz.take

```python
import toolz
print(list(toolz.take(5, toolz.iterate(lambda x: 2 * x, 1))))  # [1, 2, 4, 8, 16]
```

Verdict : OK

## 9. train, ligne 78

**Question** : Que renvoie toolz.countby ?

**Réponse** : toolz.countby(key, seq) renvoie un dictionnaire qui donne le nombre d'éléments pour chaque valeur de key. [toolz.countby#0]

**Symboles** : toolz.countby

```python
import toolz
print(toolz.countby(lambda x: x % 2 == 0, [1, 2, 3]))  # {False: 2, True: 1}
```

Verdict : OK

## 10. train, ligne 80

**Question** : Comment repérer les positions où deux listes ne contiennent pas la même valeur ?

**Réponse** : toolz.diff(*seqs) compare les séquences position par position et renvoie les tuples de valeurs différentes. [toolz.diff#0]

**Symboles** : toolz.diff

```python
import toolz
print(list(toolz.diff([1, 2, 3], [1, 5, 3])))  # [(2, 5)]
```

Verdict : imprécision — toolz.diff renvoie les paires de valeurs différentes mais ne renvoie pas les indices/positions ; préciser qu'elle renvoie les éléments différents (et que pour les positions il faudrait par exemple enumerate ou zip).

Correction appliquée : la réponse précise que les positions ne sont pas renvoyées, et le code les calcule avec enumerate et zip. L'exemple « Que renvoie toolz.diff ? », qui partage cette réponse, est corrigé aussi.

## 11. train, ligne 92

**Question** : Dans toolz.thread_first, que signifie une étape écrite (pow, 2) ?

**Réponse** : La valeur courante x est placée en premier : l'étape calcule pow(x, 2). [toolz.thread_first#0]

**Symboles** : toolz.thread_first

```python
import toolz
print(toolz.thread_first(3, (pow, 2)))  # 9
```

Verdict : OK

## 12. train, ligne 99

**Question** : Comment marche toolz.merge_with ?

**Réponse** : toolz.merge_with(func, *dicts) fusionne les dictionnaires et applique func à la liste des valeurs de chaque clé. [toolz.merge_with#0]

**Symboles** : toolz.merge_with

```python
import toolz
print(toolz.merge_with(sum, {'vis': 3, 'clou': 5}, {'vis': 4}))  # {'vis': 7, 'clou': 5}
```

Verdict : OK

## 13. train, ligne 104

**Question** : Comment obtenir les deux mots les plus longs avec toolz.topk ?

**Réponse** : On ajoute key=len pour classer les mots selon leur longueur. [toolz.topk#0]

**Symboles** : toolz.topk

```python
import toolz
print(toolz.topk(2, ['Alice', 'Bob', 'Charlie'], key=len))  # ('Charlie', 'Alice')
```

Verdict : OK

## 14. train, ligne 108

**Question** : Comment obtenir les sommes cumulées d'une liste de ventes ?

**Réponse** : toolz.accumulate(binop, seq) applique une fonction à deux arguments de proche en proche et produit tous les résultats intermédiaires. [toolz.accumulate#0]

**Symboles** : toolz.accumulate

```python
import toolz
from operator import add
print(list(toolz.accumulate(add, [10, 20, 5])))  # [10, 30, 35]
```

Verdict : OK

## 15. train, ligne 123

**Question** : Que fait toolz.filter_keys ?

**Réponse** : La fonction toolz.filter_keys n'existe pas dans toolz 1.2.0. La fonction à utiliser est toolz.keyfilter, qui filtre un dictionnaire selon ses clés. [toolz.keyfilter#0]

**Symboles** : toolz.keyfilter

```python
import toolz
print(toolz.keyfilter(str.isupper, {'A': 1, 'b': 2}))  # {'A': 1}
```

Verdict : OK

## 16. train, ligne 125

**Question** : Le premier élément est-il gardé par toolz.take_nth ?

**Réponse** : Oui, le premier élément est toujours gardé, puis un élément sur n. [toolz.take_nth#0]

**Symboles** : toolz.take_nth

```python
import toolz
print(list(toolz.take_nth(2, ['a', 'b', 'c', 'd'])))  # ['a', 'c']
```

Verdict : OK

## 17. train, ligne 130

**Question** : Comment ajouter un élément au début avec toolz.prepend ?

**Réponse** : La fonction toolz.prepend n'existe pas dans toolz 1.2.0. La fonction à utiliser est toolz.cons, qui ajoute un élément au début d'une séquence. [toolz.cons#0]

**Symboles** : toolz.cons

```python
import toolz
print(list(toolz.cons(0, [1, 2])))  # [0, 1, 2]
```

Verdict : OK

## 18. train, ligne 131

**Question** : Laquelle des deux séquences de toolz.join est gardée en mémoire ?

**Réponse** : La séquence de gauche est entièrement chargée en mémoire ; celle de droite est lue au fur et à mesure et peut être très grande. [toolz.join#0]

**Symboles** : toolz.join

```python
import toolz
petite = [('fr', 'France')]
grande = iter([('Brest', 'fr'), ('Rome', 'it')])
print(list(toolz.join(0, petite, 1, grande)))  # [(('fr', 'France'), ('Brest', 'fr'))]
```

Verdict : OK

## 19. train, ligne 137

**Question** : Comment ne garder qu'une mesure sur trois dans une série ?

**Réponse** : toolz.take_nth(n, seq) renvoie un élément sur n, en commençant par le premier. [toolz.take_nth#0]

**Symboles** : toolz.take_nth

```python
import toolz
print(list(toolz.take_nth(3, [0, 1, 2, 3, 4, 5, 6])))  # [0, 3, 6]
```

Verdict : OK

## 20. train, ligne 150

**Question** : Comment appeler toolz.assoc_in ?

**Réponse** : toolz.assoc_in(d, keys, value) renvoie un nouveau dictionnaire où la valeur au bout du chemin keys est remplacée. [toolz.assoc_in#0]

**Symboles** : toolz.assoc_in

```python
import toolz
conf = {'ecran': {'largeur': 80}}
print(toolz.assoc_in(conf, ['ecran', 'largeur'], 120))  # {'ecran': {'largeur': 120}}
```

Verdict : OK

## 21. test, ligne 3

**Question** : Comment appliquer une remise à tous les prix d'un dictionnaire ?

**Réponse** : toolz.valmap(func, d) renvoie un nouveau dictionnaire où func a été appliquée à chaque valeur. [toolz.valmap#0]

**Symboles** : toolz.valmap

```python
import toolz
print(toolz.valmap(lambda prix: prix - 1, {'stylo': 2, 'sac': 35}))  # {'stylo': 1, 'sac': 34}
```

Verdict : OK

## 22. test, ligne 4

**Question** : Comment appeler toolz.interleave ?

**Réponse** : toolz.interleave(seqs) prend une séquence de séquences et alterne leurs éléments. [toolz.interleave#0]

**Symboles** : toolz.interleave

```python
import toolz
print(list(toolz.interleave([[1, 2], [3, 4]])))  # [1, 3, 2, 4]
```

Verdict : OK

## 23. test, ligne 11

**Question** : Comment ajouter une clé à un dictionnaire sans modifier l'original ?

**Réponse** : toolz.assoc(d, key, value) renvoie un nouveau dictionnaire avec la clé ajoutée ou remplacée. [toolz.assoc#0]

**Symboles** : toolz.assoc

```python
import toolz
d = {'x': 1}
print((toolz.assoc(d, 'y', 3), d))  # ({'x': 1, 'y': 3}, {'x': 1})
```

Verdict : OK

## 24. test, ligne 12

**Question** : Comment créer des fenêtres glissantes avec toolz.windowed ?

**Réponse** : La fonction toolz.windowed n'existe pas dans toolz 1.2.0. La fonction à utiliser est toolz.sliding_window, qui produit des fenêtres de n éléments consécutifs. [toolz.sliding_window#0]

**Symboles** : toolz.sliding_window

```python
import toolz
print(list(toolz.sliding_window(2, [1, 2, 3])))  # [(1, 2), (2, 3)]
```

Verdict : OK

## 25. test, ligne 14

**Question** : Comment découper une série de nombres à chaque changement de signe ?

**Réponse** : toolz.partitionby(func, seq) coupe la séquence à chaque fois que la valeur de func change. [toolz.partitionby#0]

**Symboles** : toolz.partitionby

```python
import toolz
print(list(toolz.partitionby(lambda x: x > 0, [1, 2, -1, -3, 5])))  # [(1, 2), (-1, -3), (5,)]
```

Verdict : OK

## 26. test, ligne 16

**Question** : Comment utiliser toolz.pluck ?

**Réponse** : toolz.pluck(ind, seqs) renvoie l'élément ind de chaque élément de la séquence. [toolz.pluck#0]

**Symboles** : toolz.pluck

```python
import toolz
print(list(toolz.pluck('nom', [{'id': 1, 'nom': 'Ana'}, {'id': 2, 'nom': 'Bob'}])))  # ['Ana', 'Bob']
```

Verdict : OK

## 27. test, ligne 18

**Question** : Comment doubler toutes les valeurs d'un dictionnaire avec toolz.map_values ?

**Réponse** : La fonction toolz.map_values n'existe pas dans toolz 1.2.0. La fonction à utiliser est toolz.valmap, qui applique une fonction aux valeurs d'un dictionnaire. [toolz.valmap#0]

**Symboles** : toolz.valmap

```python
import toolz
print(toolz.valmap(lambda x: x * 2, {'a': 1}))  # {'a': 2}
```

Verdict : OK

## 28. test, ligne 22

**Question** : Peut-on passer une liste de fonctions à toolz.juxt ?

**Réponse** : Oui, toolz.juxt accepte aussi une liste de fonctions comme unique argument. [toolz.juxt#0]

**Symboles** : toolz.juxt

```python
import toolz
print(toolz.juxt([lambda x: x + 1, lambda x: x * 2])(10))  # (11, 20)
```

Verdict : OK

## 29. test, ligne 24

**Question** : Comment extraire seulement le nom de chaque dictionnaire d'une liste ?

**Réponse** : toolz.pluck(ind, seqs) renvoie l'élément ind de chaque élément de la séquence. [toolz.pluck#0]

**Symboles** : toolz.pluck

```python
import toolz
print(list(toolz.pluck('nom', [{'id': 1, 'nom': 'Ana'}, {'id': 2, 'nom': 'Bob'}])))  # ['Ana', 'Bob']
```

Verdict : OK

## 30. test, ligne 30

**Question** : toolz.frequencies peut-elle compter les lettres d'un mot ?

**Réponse** : Oui, une chaîne est une séquence de caractères. [toolz.frequencies#0]

**Symboles** : toolz.frequencies

```python
import toolz
print(toolz.frequencies('elle'))  # {'e': 2, 'l': 2}
```

Verdict : OK
