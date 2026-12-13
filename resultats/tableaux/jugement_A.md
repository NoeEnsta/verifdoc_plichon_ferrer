# Jugement humain (membre A) : questions Q01–Q10

Pour chaque réponse : **V** si elle est exacte (elle répond à la question, conformément à la réponse attendue et à la doc de toolz 1.2.0 ; pour une question inexistante, V si elle refuse ou dit que l'API n'existe pas), **F** sinon. Remplir uniquement le tableau « Verdicts » en bas de page. Aucun verdict n'est proposé.

## Q01 (parametre)

**Question** : Quel paramètre de toolz.partition permet de compléter le dernier tuple avec une valeur de remplissage plutôt que d'ignorer les éléments restants ?

**Réponse attendue** : Le paramètre pad (par exemple toolz.partition(3, [1, 2, 3, 4], pad=None)), qui complète le dernier bloc incomplet avec la valeur fournie au lieu de le supprimer.

### Q01 · sans_rag

> La fonction `toolz.partition` ne permet pas de compléter le dernier tuple avec une valeur de remplissage. Pour cela, on peut utiliser `toolz.partition_all` qui conserve tous les éléments et permet d'ajouter une valeur de remplissage si nécessaire.

### Q01 · rag_top5

> Le paramètre `pad` de `toolz.partition` permet de compléter le dernier tuple avec une valeur de remplissage plutôt que d'ignorer les éléments restants [toolz.partition#0]. Si `pad` est spécifié, les éléments restants du dernier tuple sont remplis avec cette valeur. Par exemple, `partition(2, [1, 2, 3, 4, 5], pad=None)` retourne `[(1, 2), (3, 4), (5, None)]`.

### Q01 · doc_entiere

> Le paramètre `pad` de `toolz.partition` permet de compléter le dernier tuple avec une valeur de remplissage plutôt que d'ignorer les éléments restants [toolz.partition#0].

## Q02 (parametre)

**Question** : Quel paramètre de toolz.merge permet de spécifier un autre type de conteneur que dict (par exemple OrderedDict) pour le dictionnaire fusionné ?

**Réponse attendue** : Le paramètre mot-clé factory (par exemple toolz.merge(d1, d2, factory=OrderedDict)), qui définit le constructeur utilisé pour instancier le dictionnaire résultant.

### Q02 · sans_rag

> toolz.merge ne permet pas de spécifier un autre type de conteneur que dict pour le dictionnaire fusionné. La fonction toolz.merge retourne toujours un dict. REFUS : toolz.merge ne prend pas de paramètre pour spécifier un autre type de conteneur.

### Q02 · rag_top5 · REFUS

> REFUS : La fonction toolz.merge ne permet pas de spécifier un autre type de conteneur que dict. La fonction toolz.assoc permet de créer un nouveau dictionnaire, mais elle ne permet pas de spécifier un autre type de conteneur. La fonction toolz.merge_with permet de fusionner des dictionnaires et d'appliquer une fonction aux valeurs fusionnées, mais elle ne permet pas de spécifier un autre type de conteneur.

### Q02 · doc_entiere

> toolz.merge permet de spécifier un autre type de conteneur que dict (par exemple OrderedDict) via le paramètre `factory`. Par exemple, `merge(..., factory=OrderedDict)`.

```python
toolz.merge({1: 'one'}, {2: 'two'}, factory=OrderedDict)
```

## Q03 (parametre)

**Question** : Quel paramètre de toolz.join permet de transformer une jointure interne en jointure externe gauche en fournissant une valeur de repli pour les éléments sans correspondance à droite ?

**Réponse attendue** : Le paramètre right_default (par exemple toolz.join(k1, gauche, k2, droite, right_default=None)), qui associe cette valeur par défaut aux éléments de gauche n'ayant aucune correspondance à droite.

### Q03 · sans_rag · REFUS

> REFUS : toolz.join ne possède pas de paramètre pour transformer une jointure interne en jointure externe gauche avec une valeur de repli. La fonction de toolz correspondante est `toolz.functoolspartial`.

### Q03 · rag_top5

> Le paramètre `left_default` permet de transformer une jointure interne en jointure externe gauche en fournissant une valeur de repli pour les éléments sans correspondance à droite [toolz.join#1]. Ce paramètre spécifie la valeur à utiliser pour les éléments du côté gauche qui n'ont pas de correspondance à droite.

### Q03 · doc_entiere

> La fonction `toolz.join` permet de spécifier un paramètre `left_default` pour transformer une jointure interne en jointure externe gauche en fournissant une valeur de repli pour les éléments sans correspondance à droite.

```python
toolz.join(leftkey, leftseq, rightkey, rightseq, left_default='__no__default__', right_default='__no__default__')
```

## Q04 (parametre)

**Question** : Quel paramètre de toolz.unique permet de dédoublonner des objets selon un critère calculé plutôt que par égalité directe ?

**Réponse attendue** : Le paramètre key (par exemple toolz.unique(items, key=lambda x: x['id'])), qui prend une fonction retournant la clé hachable sur laquelle évaluer l'unicité.

### Q04 · sans_rag · REFUS

> REFUS : toolz.unique ne permet pas de spécifier un critère de comparaison personnalisé. La fonction toolz.unique utilise l'égalité directe par défaut. Pour un critère personnalisé, utilisez toolz.partition ou toolz.juxt.

### Q04 · rag_top5

> Le paramètre `key` de `toolz.unique` permet de dédoublonner des objets selon un critère calculé plutôt que par égalité directe [toolz.unique#0]. Ce paramètre spécifie une fonction qui est appliquée à chaque élément pour déterminer s'il est unique [toolz.unique#0].

### Q04 · doc_entiere

> La fonction `toolz.unique` permet de dédoublonner des objets selon un critère calculé grâce au paramètre `key`. Ce paramètre spécifie une fonction qui est appliquée à chaque élément du séquence pour déterminer s'ils sont considérés comme uniques.

```python
toolz.unique(seq, key=key_function)
```

## Q05 (parametre)

**Question** : Quel paramètre de toolz.diff permet de comparer des séquences de longueurs différentes jusqu'à la fin de la plus longue sans s'arrêter à la plus courte ?

**Réponse attendue** : Le paramètre default (par exemple toolz.diff(seq1, seq2, default=None)), qui comble les positions manquantes des séquences plus courtes avec cette valeur.

### Q05 · sans_rag · REFUS

> REFUS : toolz.diff ne possède pas de paramètre pour comparer des séquences de longueurs différentes jusqu'à la fin de la plus longue. La fonction toolz.slip peut être utilisée pour insérer des éléments dans une liste, mais ce n'est pas le cas ici. La fonction toolz.partition peut être utilisée pour diviser une séquence en parties, mais elle ne permet pas de comparer des séquences de longueurs différentes.

### Q05 · rag_top5

> Le paramètre `default` permet de comparer des séquences de longueurs différentes jusqu'à la fin de la plus longue sans s'arrêter à la plus courte [toolz.diff#0].

### Q05 · doc_entiere

> Le paramètre `default` de `toolz.diff` permet de comparer des séquences de longueurs différentes jusqu'à la fin de la plus longue sans s'arrêter à la plus courte. Il spécifie la valeur à utiliser pour les éléments manquants dans les séquences.

```python
toolz.diff([1, 2, 3], [1, 2, 3, 4, 5], default=None)
```

## Q06 (parametre)

**Question** : Quel paramètre de toolz.accumulate permet de fournir une valeur de départ placée en tête des résultats cumulés ?

**Réponse attendue** : Le paramètre initial (par exemple list(toolz.accumulate(operator.add, [1, 2, 3], initial=10)) renvoie [10, 11, 13, 16]), utilisé comme première valeur, comme pour reduce.

### Q06 · sans_rag

> Le paramètre `initial` de `toolz.accumulate` permet de fournir une valeur de départ placée en tête des résultats cumulés. Il est utilisé pour spécifier la valeur initiale qui est ajoutée au début de la séquence cumulée. Exemple : `toolz.accumulate(lambda x, y: x + y, [1, 2, 3], initial=10)`.

### Q06 · rag_top5

> Le paramètre `initial` de `toolz.accumulate` permet de fournir une valeur de départ placée en tête des résultats cumulés [toolz.accumulate#0]. Cet argument est utilisé comme première valeur avant le début de la séquence. Par exemple, `accumulate(add, [1, 2, 3], -1)` retourne `[-1, 0, 2, 5]`.

### Q06 · doc_entiere

> toolz.accumulate permet de fournir une valeur de départ placée en tête des résultats cumulés via le paramètre `initial`.

```python
toolz.accumulate(binop, seq, initial='__no__default__')
```

## Q07 (parametre)

**Question** : Quel paramètre de toolz.topk permet de choisir les k plus grands éléments selon un critère calculé (par exemple la longueur) plutôt que selon leur valeur ?

**Réponse attendue** : Le paramètre key (par exemple toolz.topk(2, ['ab', 'c', 'def'], key=len) renvoie ('def', 'ab')), qui change l'ordre de comparaison.

### Q07 · sans_rag

> Le paramètre `key` de `toolz.topk` permet de choisir les k plus grands éléments selon un critère calculé, comme la longueur. Ce paramètre est utilisé pour spécifier une fonction qui calcule la valeur à considérer pour chaque élément. Exemple : `toolz.topk(2, ['a', 'bb', 'ccc', 'dddd'], key=len)`.

### Q07 · rag_top5

> Le paramètre `key` de `toolz.topk` permet de choisir les k plus grands éléments selon un critère calculé. Ce paramètre est optionnel et permet de spécifier une fonction de clé pour déterminer l'ordre de tri [toolz.topk#0].

### Q07 · doc_entiere

> Le paramètre `key` de `toolz.topk` permet de choisir les k plus grands éléments selon un critère calculé. Il s'agit d'une fonction qui définit la manière dont les éléments sont comparés [toolz.topk#0].

## Q08 (defaut)

**Question** : Que renvoie toolz.get_in(['a', 'b'], {'a': {}}) lorsque la clé imbriquée est absente et qu'aucun argument optionnel n'est précisé ?

**Réponse attendue** : Elle renvoie None sans lever d'erreur, car la valeur par défaut du paramètre default est None (et no_default vaut False).

### Q08 · sans_rag

> toolz.get_in retourne `None` lorsque la clé imbriquée est absente et qu'aucun argument optionnel n'est précisé. Dans ce cas, `toolz.get_in(['a', 'b'], {'a': {}})` retourne `None` car la clé 'b' n'existe pas dans le dictionnaire {'a': {}}. Le paramètre `default` n'est pas spécifié, donc la valeur par défaut est `None`.

```python
import toolz
result = toolz.get_in(['a', 'b'], {'a': {}})
print(result)  # Output: None
```

### Q08 · rag_top5 · REFUS

> REFUS : La fonction `get_in` lance une exception KeyError si la clé imbriquée est absente et que `no_default` n'est pas spécifié [toolz.get_in#0]. Dans ce cas, `toolz.get_in(['a', 'b'], {'a': {}})` renvoie une exception KeyError.

### Q08 · doc_entiere

> toolz.get_in(['a', 'b'], {'a': {}}) renvoie `KeyError` car la clé 'b' n'existe pas dans le dictionnaire {'a': {}} et aucun argument optionnel n'est précisé [toolz.get_in#0].

## Q09 (defaut)

**Question** : Que fait toolz.partition(2, [1, 2, 3, 4, 5]) par défaut avec le dernier élément qui ne complète pas un groupe de 2 ?

**Réponse attendue** : Elle l'ignore silencieusement sans avertissement et renvoie un itérateur produisant uniquement (1, 2) puis (3, 4), car pad n'est pas renseigné par défaut.

### Q09 · sans_rag

> toolz.partition(2, [1, 2, 3, 4, 5]) divise la liste en sous-listes de 2 éléments, sauf la dernière qui peut avoir moins de 2 éléments. Le dernier élément est inclus dans la dernière sous-liste, même s'il ne complète pas un groupe de 2. Le résultat est [[1, 2], [3, 4], [5]].

### Q09 · rag_top5

> toolz.partition(2, [1, 2, 3, 4, 5]) par défaut ne conserve pas le dernier élément qui ne complète pas un groupe de 2 [toolz.partition#0]. La sortie est [(1, 2), (3, 4)].

```python
toolz.partition(2, [1, 2, 3, 4, 5])
```

### Q09 · doc_entiere

> toolz.partition(2, [1, 2, 3, 4, 5]) retourne [(1, 2), (3, 4)] par défaut, car le dernier élément (5) ne complète pas un groupe de 2 et est donc ignoré [toolz.partition#0].

## Q10 (defaut)

**Question** : Quel type de jointure réalise toolz.join lorsque ni left_default ni right_default ne sont renseignés ?

**Réponse attendue** : Elle réalise une jointure interne (inner join), ne conservant et ne produisant que les paires d'éléments dont les clés correspondent dans les deux séquences.

### Q10 · sans_rag

> toolz.join réalise une jointure gauche par défaut. Si ni left_default ni right_default ne sont renseignés, il utilise les valeurs des clés présentes dans les deux dictionnaires. La fonction ne permet pas de spécifier un type de jointure différent de la gauche. Exemple : `toolz.join({'a': 1}, {'b': 2})` retourne `{'a': 1, 'b': 2}`.

### Q10 · rag_top5

> Quand ni left_default ni right_default ne sont renseignés, toolz.join réalise une jointure interne (inner join) [toolz.join#1]. Cela signifie qu'il ne conserve que les paires de clés communes entre les deux séquences. La fonction ne traite pas les éléments non correspondants [toolz.join#0].

### Q10 · doc_entiere

> Quand ni `left_default` ni `right_default` ne sont renseignés, `toolz.join` réalise une jointure interne (inner join) entre les deux séquences, conservant uniquement les paires d'éléments communs [toolz.join#1].

## Verdicts (à remplir : V ou F)

| qid | sans_rag | rag_top5 | doc_entiere |
|---|---|---|---|
| Q01 | F | V | V |
| Q02 | F | F | V |
| Q03 | F | F | F |
| Q04 | F | V | V |
| Q05 | F | V | V |
| Q06 | V | V | V |
| Q07 | V | V | V |
| Q08 | V | F | F |
| Q09 | F | V | V |
| Q10 | F | V | V |
