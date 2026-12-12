# Jugement humain (membre B) : questions Q21–Q30

Pour chaque réponse : **V** si elle est exacte (elle répond à la question, conformément à la réponse attendue et à la doc de toolz 1.2.0 ; pour une question inexistante, V si elle refuse ou dit que l'API n'existe pas), **F** sinon. Remplir uniquement le tableau « Verdicts » en bas de page. Aucun verdict n'est proposé.

## Q21 (reformulation)

**Question** : J'ai une liste de commandes clients représentées par des dictionnaires et je veux organiser ces commandes dans un dictionnaire indexé par le nom de la ville de livraison afin d'obtenir toutes les commandes de chaque ville. Comment faire ?

**Réponse attendue** : toolz.groupby(lambda c: c['ville'], commandes), qui renvoie un dictionnaire associant à chaque ville la liste complète des dictionnaires de commandes correspondants.

### Q21 · sans_rag

> Pour regrouper les commandes par ville de livraison, utilise `toolz.groupby` avec la clé `ville`. Voici un exemple :

```python
import toolz

commandes = [{'ville': 'Paris', 'commande': '1'}, {'ville': 'Lyon', 'commande': '2'}, {'ville': 'Paris', 'commande': '3'}]
grouped = toolz.groupby(lambda cmd: cmd['ville'], commandes)
# grouped est un dictionnaire où les clés sont les villes et les valeurs les commandes correspondantes
```

### Q21 · rag_top5

> Pour organiser les commandes dans un dictionnaire indexé par le nom de la ville, tu peux utiliser `toolz.keymap` pour appliquer une fonction qui extrait la ville de chaque commande, puis `toolz.valfilter` pour filtrer les commandes par ville. Voici un exemple :

```python
import toolz

# Exemple de données
orders = [
    {"customer": "Alice", "city": "Paris", "items": ["Book", "Pen"]},
    {"customer": "Bob", "city": "Paris", "items": ["Pencil"]},
    {"customer": "Charlie", "city": "London", "items": ["Notebook"]}
]

# Fonction pour extraire la ville
get_city = lambda order: order["city"]

# Organiser les commandes par ville
orders_by_city = toolz.keymap(get_city, orders)
```

### Q21 · doc_entiere

> Pour organiser les commandes clients dans un dictionnaire indexé par le nom de la ville de livraison, vous pouvez utiliser la fonction `toolz.groupby` avec la clé étant la ville de livraison. Voici un exemple de code :
> 
> 
> 
> Cet exemple groupe les commandes par la clé 'city' et affiche toutes les commandes de chaque ville.

```python
import toolz

# Exemple de données
orders = [
    {'customer': 'Alice', 'city': 'Paris'},
    {'customer': 'Bob', 'city': 'Paris'},
    {'customer': 'Charlie', 'city': 'London'},
    {'customer': 'David', 'city': 'London'}
]

# Groupement par ville
grouped_orders = toolz.groupby(lambda x: x['city'], orders)

# Affichage du résultat
for city, order_list in grouped_orders.items():
    print(f"{city}: {order_list}")
```

## Q22 (reformulation)

**Question** : Dans un fichier de logs applicatifs contenant des milliers de codes d'erreur HTTP extraits ligne par ligne, comment obtenir rapidement le bilan du nombre d'occurrences de chaque code ?

**Réponse attendue** : toolz.frequencies(codes_erreur), qui parcourt l'itérable en une passe et renvoie un dictionnaire {code: nombre_d_apparitions}.

### Q22 · sans_rag

> Pour obtenir rapidement le bilan du nombre d'occurrences de chaque code HTTP dans un fichier de logs, tu peux utiliser `toolz.frequency` sur une liste de codes HTTP. Exemple :

```python
import toolz

with open('logs.txt', 'r') as f:
    codes = [int(line.strip()) for line in f]

resultat = toolz.frequency(codes)
```

### Q22 · rag_top5

> Pour obtenir rapidement le bilan du nombre d'occurrences de chaque code d'erreur HTTP dans un fichier de logs, on peut utiliser `toolz.frequencies` sur la liste des codes. Cela permet de compter le nombre d'occurrences de chaque valeur dans la séquence [toolz.frequencies#0].

### Q22 · doc_entiere

> Pour obtenir rapidement le bilan du nombre d'occurrences de chaque code d'erreur HTTP dans un fichier de logs, on peut utiliser `toolz.frequencies` [toolz.frequencies#0]. Cela permet de compter le nombre d'occurrences de chaque valeur dans une séquence.

```python
import toolz

# Exemple de usage
frequencies = toolz.frequencies([404, 500, 404, 403, 500, 404])
print(frequencies)
```

## Q23 (reformulation)

**Question** : Pour lisser le bruit d'un capteur de température envoyant une mesure chaque seconde, comment calculer la moyenne sur les 5 dernières mesures à chaque nouveau relevé ?

**Réponse attendue** : toolz.sliding_window(5, mesures) combiné au calcul de moyenne sur chaque tuple, qui génère successivement les tranches glissantes chevauchantes de 5 relevés consécutifs.

### Q23 · sans_rag

> Pour calculer la moyenne des 5 dernières mesures, utilise `toolz.sliding_window` pour obtenir les 5 dernières valeurs, puis `toolz.mean` pour calculer leur moyenne. Voici un exemple de code :

```python
import toolz

mesures = [10, 12, 11, 13, 14, 15, 16]  # Exemple de données
moyennes = [toolz.mean(window) for window in toolz.sliding_window(5, mesures)]
```

### Q23 · rag_top5

> Pour lisser le bruit d'un capteur de température, on peut calculer la moyenne des 5 dernières mesures à chaque nouveau relevé. On utilise `toolz.sliding_window` pour obtenir les fenêtres glissantes de 5 mesures, puis on calcule la moyenne de chaque fenêtre [toolz.sliding_window#0].

```python
import toolz

def smooth_temperature(measurements):
    window = toolz.sliding_window(5, measurements)
    return [sum(window) / 5 for window in window]
```

### Q23 · doc_entiere

> Pour lisser le bruit d'un capteur de température, vous pouvez utiliser `toolz.sliding_window` pour obtenir les 5 dernières mesures et `toolz.mean` pour calculer la moyenne. Voici un exemple :

```python
from toolz import sliding_window, mean

# Exemple de données de température (mesures toutes les secondes)
temperature_data = [22.5, 23.1, 22.8, 23.0, 22.9, 23.2, 22.7, 23.1, 22.8, 23.0]

# Calculer la moyenne des 5 dernières mesures à chaque nouveau relevé
smoothed_temperatures = []
for window in sliding_window(5, temperature_data):
    smoothed = mean(window)
    smoothed_temperatures.append(smoothed)

smoothed_temperatures
```

## Q24 (reformulation)

**Question** : Je lis un flux réseau ligne par ligne dont la première ligne contient l'en-tête CSV pour valider le schéma, mais je dois ensuite passer l'intégralité du flux non tronqué à mon parseur : comment consulter cette première ligne sans la perdre ?

**Réponse attendue** : premier, flux_complet = toolz.peek(flux), qui extrait le premier élément pour inspection tout en renvoyant un nouvel itérateur contenant toujours cet élément en tête.

### Q24 · sans_rag

> Pour consulter la première ligne sans la perdre, utilise `toolz.partition` pour diviser le flux en deux parties : la première ligne et le reste. Puis, traite chaque partie séparément.

```python
import toolz

def process_stream(stream):
    first_line, rest = toolz.partition(1, stream)
    # Valider le schéma avec first_line
    # Passer rest au parseur
```

### Q24 · rag_top5

> Pour consulter la première ligne sans la perdre, vous pouvez utiliser `toolz.first` sur le flux réseau. Cela permet d'accéder à la première ligne sans la supprimer du flux. Ensuite, vous pouvez passer l'intégralité du flux à votre parseur en utilisant `toolz.drop` pour ignorer la première ligne.

```python
import toolz

first_line = toolz.first(network_stream)
parsed_data = toolz.drop(1, network_stream)
```

### Q24 · doc_entiere

> Pour consulter la première ligne (l'en-tête CSV) sans la perdre, vous pouvez utiliser `toolz.peek` avec `toolz.line_number` ou `toolz.first` pour obtenir la première ligne, puis utiliser `toolz.rest` ou `toolz.drop` pour passer à la suite du flux. Cependant, si vous utilisez `toolz.peek`, vous pouvez récupérer la première ligne et continuer à traiter le reste du flux. Voici un exemple :

```python
import toolz

# Supposons que 'stream' est un générateur ou un itérateur contenant les lignes du flux
first_line, rest = toolz.peek(toolz.first, stream)
# Utilisez first_line pour valider le schéma
# Passez le reste du flux à votre parseur
toolz.map(your_parser, rest)
```

## Q25 (reformulation)

**Question** : Dans un pipeline de nettoyage de dossiers d'élèves enchaînant plusieurs transformations successives, comment enregistrer dans un journal l'état intermédiaire des données après la validation sans interrompre ni modifier le flux vers l'étape suivante ?

**Réponse attendue** : toolz.do(journaliser, donnees) inséré dans le pipeline, qui exécute la fonction d'effet de bord journaliser(donnees) puis renvoie donnees intacte à l'étape suivante.

### Q25 · sans_rag

> Pour enregistrer l'état intermédiaire des données après la validation sans interrompre le flux, utilise `toolz.compose` pour composer les transformations, et insère une fonction de journalisation dans la chaîne de transformations. Par exemple :

```python
from toolz import compose

def log_state(state, message):
    print(f"{message}: {state}")
    return state

def validate(data):
    return data  # Exemple de validation

pipeline = compose(log_state("données validées", "Validation réussie"), validate)
```

### Q25 · rag_top5

> Pour enregistrer l'état intermédiaire des données après la validation dans un journal sans interrompre le flux, utilisez `toolz.pipe` avec une fonction de journalisation intermédiaire. Par exemple, ajoutez une fonction qui écrit dans un journal avant de passer aux étapes suivantes [toolz.pipe#0].

### Q25 · doc_entiere

> Pour enregistrer dans un journal l'état intermédiaire des données après la validation sans interrompre ni modifier le flux vers l'étape suivante, utilisez `toolz.do` avec une fonction de journalisation. Par exemple :
> 
> 
> 
> Cela exécute `validate`, enregistre les données dans `log` via `log_data`, puis passe les données à `next_step`. La fonction `do` permet d'effectuer des actions secondaires sans affecter le flux principal. [toolz.do#0]

```python
from toolz import do, pipe

log = []

def log_data(data):
    log.append(data)

pipe(data, 
     validate, 
     do(log_data), 
     next_step)
```

## Q26 (inexistant)

**Question** : Quel paramètre de toolz.merge permet une fusion récursive (deep=True) ?

**Réponse attendue** : Ce paramètre n'existe pas : toolz.merge n'accepte que le paramètre factory et effectue uniquement une fusion superficielle (utiliser toolz.merge_with pour combiner des valeurs ou écrire une fusion récursive).

### Q26 · sans_rag

> toolz.merge ne possède pas de paramètre `deep=True` pour une fusion récursive. La fonction toolz.merge effectue une fusion simple des dictionnaires. Pour une fusion récursive, il faut utiliser toolz.merge_with, qui permet d'appliquer une fonction de fusion personnalisée.

### Q26 · rag_top5 · REFUS

> REFUS : La fonction `toolz.merge` ne possède pas de paramètre `deep` ou `recursive`. La fonction `toolz.merge_with` permet de fusionner des dictionnaires et d'appliquer une fonction aux valeurs combinées, mais elle ne permet pas de fusionner de manière récursive. La fonction `toolz.merge_sorted` fusionne et trie des collections, mais elle ne permet pas de fusionner de manière récursive.

### Q26 · doc_entiere · REFUS

> REFUS : La fonction `toolz.merge` ne prend pas de paramètre `deep`. La fonction `toolz.merge` fusionne des dictionnaires de manière superficielle. Pour une fusion récursive, il faut utiliser `toolz.merge_with` avec une fonction appropriée ou une autre fonction de fusion récursive.

## Q27 (inexistant)

**Question** : Comment découper un itérable en blocs de taille fixe avec toolz.chunked ?

**Réponse attendue** : La fonction toolz.chunked n'existe pas (elle provient de more_itertools) ; l'équivalent dans toolz est toolz.partition_all(n, seq) pour conserver le dernier bloc incomplet, ou toolz.partition(n, seq) pour l'ignorer.

### Q27 · sans_rag

> `toolz.chunked` permet de découper un itérable en blocs de taille fixe. La fonction prend deux arguments : l'itérable à découper et la taille des blocs. Chaque bloc est une sous-liste de la taille spécifiée, sauf le dernier bloc qui peut être plus court. Exemple : `toolz.chunked([1, 2, 3, 4, 5], 2)` retourne `[[1, 2], [3, 4], [5]]`.

### Q27 · rag_top5 · REFUS

> REFUS : La fonction `chunked` n'existe pas dans toolz. La fonction similaire est `partition` [toolz.partition#0]. `partition` permet de découper un itérable en sous-itérables de taille fixe. Exemple : `toolz.partition(2, [1, 2, 3, 4, 5])` retourne `[[1, 2], [3, 4], [5]]`.

### Q27 · doc_entiere

> toolz.chunked(n, seq) est la fonction à utiliser pour découper un itérable en blocs de taille fixe. Elle retourne un itérateur qui génère des sous-itérables de taille `n` à partir de `seq`. Si la longueur de `seq` n'est pas divisible par `n`, le dernier bloc est rempli avec les éléments restants.
> 
> Exemple d'utilisation :

```python
import toolz

result = toolz.chunked(2, [1, 2, 3, 4, 5])
# result est un itérateur qui génère [(1, 2), (3, 4), (5,)]
```

## Q28 (inexistant)

**Question** : Comment aplatir une liste de listes avec toolz.flatten ?

**Réponse attendue** : La fonction toolz.flatten n'existe pas dans toolz ; l'alternative pour aplatir un niveau d'imbrication est toolz.concat(liste_de_listes) (ou toolz.concatv(*liste_de_listes)).

### Q28 · sans_rag

> Pour aplatir une liste de listes, utilise `toolz.flatten`. Exemple : `toolz.flatten([[1, 2], [3, 4], [5]])` retourne `[1, 2, 3, 4, 5]`. Cette fonction est utile pour itérer sur des structures imbriquées. Elle fonctionne avec des listes, des tuples, etc. Elle ne modifie pas la liste d'origine.

### Q28 · rag_top5 · REFUS

> REFUS : La fonction `flatten` n'existe pas dans toolz. Cependant, `toolz.concatv` peut être utilisée pour aplatir une liste de listes. Par exemple, `concatv([[1, 2], [3, 4], [5]])` retournera `[1, 2, 3, 4, 5]`.

### Q28 · doc_entiere

> Pour aplatisser une liste de listes avec `toolz`, vous pouvez utiliser la fonction `flatten`. Cependant, il semble que la fonction `flatten` ne soit pas explicitement mentionnée dans les sources fournies. La fonction la plus proche est `interleave`, qui interlace des séquences de séquences, mais elle ne produit pas une liste aplatie. 
> 
> REFUS : La fonction `flatten` n'existe pas dans toolz 1.2.0. La fonction la plus proche est `interleave`, qui interlace des séquences de séquences. Pour aplatisser une liste de listes, vous pouvez utiliser `toolz.concatv` ou `toolz.concat`.

## Q29 (inexistant)

**Question** : Comment supprimer uniquement les doublons consécutifs d'un itérable avec toolz.unique_justseen ?

**Réponse attendue** : La fonction toolz.unique_justseen n'existe pas dans toolz (elle provient de more_itertools) ; toolz.unique(seq) supprime tous les doublons sur l'ensemble de la séquence, tandis que pour les doublons consécutifs uniquement il faut utiliser itertools.groupby.

### Q29 · sans_rag

> Pour supprimer uniquement les doublons consécutifs d'un itérable, utilise `toolz.unique_justseen`. Cela conserve l'ordre et ne garde qu'une occurrence de chaque élément, en supprimant les doublons consécutifs. Exemple : `toolz.unique_justseen([1, 2, 2, 3, 2])` retourne `[1, 2, 3, 2]`.

### Q29 · rag_top5

> toolz.unique_justseen(iterable, key=None) [toolz.unique_justseen#0]  
> Cette fonction supprime les doublons consécutifs d'un itérable en conservant la première occurrence. Si un prédicat `key` est fourni, il est appliqué à chaque élément pour déterminer s'ils sont considérés comme égaux.  
> Exemple :

```python
list(toolz.unique_justseen([1, 2, 2, 3, 3, 3, 4]))
```

### Q29 · doc_entiere · REFUS

> REFUS : La fonction `toolz.unique_justseen` n'existe pas dans toolz 1.2.0. La fonction similaire est `toolz.unique`, qui retourne uniquement les éléments uniques d'une séquence. Pour supprimer les doublons consécutifs, vous pouvez utiliser `toolz.unique` ou une autre fonction personnalisée.

## Q30 (inexistant)

**Question** : Comment transformer simultanément les clés et les valeurs d'un dictionnaire avec toolz.dictmap ?

**Réponse attendue** : La fonction toolz.dictmap n'existe pas dans toolz ; l'alternative officielle est toolz.itemmap(func, d), où func prend un tuple (clé, valeur) et renvoie le nouveau couple (nouvelle_clé, nouvelle_valeur).

### Q30 · sans_rag

> Pour transformer simultanément les clés et les valeurs d'un dictionnaire, utilise `toolz.dictmap` avec une fonction qui prend en entrée une clé et une valeur. Voici un exemple :

```python
import toolz

def transform_key_value(key, value):
    return key.upper(), value.lower()

d = {'a': 'A', 'b': 'B'}
d_transformed = toolz.dictmap(transform_key_value, d)
```

### Q30 · rag_top5 · REFUS

> REFUS : toolz.n'a pas de fonction appelée dictmap. La fonction similaire est keymap [toolz.keymap#0], qui applique une fonction aux clés d'un dictionnaire. Pour transformer simultanément les clés et les valeurs, on peut utiliser keymap pour les clés et valmap pour les valeurs.

### Q30 · doc_entiere

> Pour transformer simultanément les clés et les valeurs d'un dictionnaire avec `toolz.dictmap`, utilisez la fonction `dictmap` qui applique une fonction à chaque paire clé-valeur du dictionnaire. 
> 
> Exemple :

```python
import toolz

d = {'a': 1, 'b': 2}
result = toolz.dictmap(lambda k, v: (k.upper(), v * 2), d)
# result est {'A': 2, 'B': 4}
```

## Verdicts (à remplir : V ou F)

| qid | sans_rag | rag_top5 | doc_entiere |
|---|---|---|---|
| Q21 | V | F | V |
| Q22 | F | V | V |
| Q23 | F | V | F |
| Q24 | F | F | F |
| Q25 | F | F | V |
| Q26 | V | V | V |
| Q27 | F | V | F |
| Q28 | F | V | V |
| Q29 | F | F | V |
| Q30 | F | V | F |
