# Corrections issues de la vérification croisée

Chaque ligne : identifiant, problème relevé, correction apportée, qui l'a relevé ou décidé.
Les réponses ont été vérifiées en exécutant `toolz` 1.2.0.

| id | Problème | Correction | Relevé par |
|---|---|---|---|
| Q18 | La réponse annonçait une `ValueError` pour `toolz.nth(-1, [10, 20, 30])`. Sur une liste, `nth` indexe directement et renvoie 30 sans erreur. La `ValueError` (levée par `itertools.islice`) n'apparaît que sur un itérateur. | Question réécrite avec `toolz.nth(-1, iter([10, 20, 30]))`. La réponse précise que sur une liste le résultat est 30. | B |
| Q17 | Pour `toolz.memoize` appelée avec une liste, la réponse citait le message « unhashable type ». L'exception est bien une `TypeError`, mais son message est « Arguments to memoized function must be hashable ». | Message corrigé dans `reponse_attendue`. | B |
| Q02 | La réponse (paramètre `factory`) est juste à l'exécution, mais la doc de `toolz.merge` dans le corpus ne mentionne pas `factory` (signature `(*dicts, **kwargs)`) : la preuve citée (« Merge a collection of dictionaries ») ne soutient pas la réponse, et un système fidèle aux sources devrait refuser. | Question gardée telle quelle (décision de B, 09/12) ; signalée comme « réponse hors de la doc » pour l'analyse d'erreurs. | B |
| Q38 | La réponse propose `toolz.first(filter(pred, seq))` sans dire que cet appel lève `StopIteration` quand aucun élément ne satisfait le prédicat (vérifié). | Ajouté dans `reponse_attendue` : lève `StopIteration` si aucun élément ne convient, et `next(filter(pred, seq), defaut)` pour obtenir une valeur par défaut (décision de A, 09/12). | A |
| Q26 | La réponse affirme que `toolz.merge` « n'accepte que le paramètre factory ». C'est juste à l'exécution (`deep=True` lève `TypeError`), mais `factory` n'apparaît pas dans la doc de `merge` du corpus : c'est le même cas que Q02. | Question gardée telle quelle (décision de A, 09/12) ; signalée comme « réponse hors de la doc » pour l'analyse d'erreurs. | A |

## Remarques de la relecture (sans correction)

Relecture de Q01–Q20 par B le 09/12 : les 20 réponses ont été réexécutées sur `toolz` 1.2.0 et sont justes ;
les 20 extraits `contient` figurent bien dans la doc du symbole cité.

- Q10, Q12, Q13, Q14, Q16, Q18, Q19 : la doc du symbole ne décrit pas le comportement demandé (exception ou cas
  limite : `first` sur un itérable vide, `take`/`drop` au-delà de la fin, `sliding_window` trop court, `nth`
  négatif sur un itérateur, `peek` sur un itérateur vide, jointure interne par défaut). La preuve renvoie à la
  première ligne de la doc. Les réponses sont justes, mais elles demandent de raisonner au-delà des sources :
  un système qui refuse quand la doc est muette peut échouer sur ces questions. Gardées telles quelles (décision
  de B), à suivre dans l'analyse d'erreurs.

Relecture de Q21–Q40 par A le 09/12 : les 20 réponses ont été réexécutées sur `toolz` 1.2.0 et sont justes. Les
symboles de preuve sont les bons et les extraits `contient` figurent dans leur doc. Les 7 reformulations (Q21–Q25,
Q36, Q37) ne contiennent pas le nom de la fonction. Les noms des questions `inexistant` sont vraiment absents de
toolz : `chunked`, `flatten`, `unique_justseen`, `dictmap` et `first_true` donnent `ImportError` et n'existent
dans aucun sous-module (`curried`, `sandbox`…) ; `merge(..., deep=True)` lève `TypeError` ; la signature de
`groupby` est `(key, seq)`, sans `sort`.

- Q21–Q40 : `verifie_par: "A"` avait été rempli d'avance par B, avant la relecture. Gardé, puisque la relecture
  est maintenant faite (décision de A).
- Q37 : la réponse donne un résultat d'exemple (`{'courses': 50, 'loisirs': 15}`) alors que la question ne fournit
  pas de données. Laissé tel quel : c'est un exemple illustratif (décision de A).
- Q32 : l'extrait `the final tuple is dropped if` est coupé par un retour à la ligne dans la doc. Il reste reconnu,
  car `evaluer.py` normalise les espaces (vérifié avec sa fonction `norm`).

## Tâches

| id | Problème | Correction | Relevé par |
|---|---|---|---|
| T15 | L'énoncé (« renvoie le dictionnaire {ville: nombre} ») ne disait pas ce qui est compté. Deux lectures raisonnables échouaient aux tests (vérifié) : compter les utilisateurs par ville, et mettre 0 pour les villes sans achat. Il ne disait pas non plus que les achats d'un `user_id` inconnu sont ignorés. | Énoncé précisé : « {ville: nombre d'achats} ; les villes sans achat n'apparaissent pas, les achats d'un user_id absent de users sont ignorés ». Tests inchangés (décision de A, 09/12). | A |
| T14 | L'énoncé ne disait pas que le résultat est une liste, alors que `toolz.unique` renvoie un générateur : la solution `toolz` la plus directe, sans `list(...)`, échouait (vérifié). L'énoncé parlait aussi d'une « liste de listes », alors qu'un test passe des itérateurs. | Énoncé précisé : « renvoie la liste des paires restantes dans l'ordre ; listes peut être un itérable d'itérables ». Tests inchangés (décision de A, 09/12). | A |

### Remarques de la relecture (sans correction)

Relecture de T09–T15 par A le 09/12 : `scripts/verifier_taches.py` passe sur les 7 tâches (la référence passe les
tests, une solution vide échoue). Plusieurs solutions naïves ont aussi été essayées, et les tests les font
échouer : T10 qui n'attrape que `KeyError` (plante sur `{'a': 5}` avec le chemin `['a', 'b']`), T13 avec `>` au
lieu de `>=`, T11 qui modifie le premier dictionnaire en place.

- T09–T15 : `verifie_par: "A"` avait été rempli d'avance par B, avant la relecture. Gardé, puisque la relecture
  est maintenant faite (décision de A).
- T09 : marquée `difficile`, mais une ligne avec `collections.Counter`, sans `toolz`, passe tous les tests. Elle
  respecte la définition du plan (deux fonctions `toolz` combinées) : gardée en `difficile` (décision de A).
