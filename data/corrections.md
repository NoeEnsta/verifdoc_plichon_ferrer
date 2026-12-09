# Corrections issues de la vérification croisée

Chaque ligne : identifiant, problème relevé, correction apportée, qui l'a relevé ou décidé.
Les réponses ont été vérifiées en exécutant `toolz` 1.2.0.

| id | Problème | Correction | Relevé par |
|---|---|---|---|
| Q18 | La réponse annonçait une `ValueError` pour `toolz.nth(-1, [10, 20, 30])`. Sur une liste, `nth` indexe directement et renvoie 30 sans erreur. La `ValueError` (levée par `itertools.islice`) n'apparaît que sur un itérateur. | Question réécrite avec `toolz.nth(-1, iter([10, 20, 30]))`. La réponse précise que sur une liste le résultat est 30. | B |
| Q17 | Pour `toolz.memoize` appelée avec une liste, la réponse citait le message « unhashable type ». L'exception est bien une `TypeError`, mais son message est « Arguments to memoized function must be hashable ». | Message corrigé dans `reponse_attendue`. | B |
| Q02 | La réponse (paramètre `factory`) est juste à l'exécution, mais la doc de `toolz.merge` dans le corpus ne mentionne pas `factory` (signature `(*dicts, **kwargs)`) : la preuve citée (« Merge a collection of dictionaries ») ne soutient pas la réponse, et un système fidèle aux sources devrait refuser. | Question gardée telle quelle (décision de B, 09/12) ; signalée comme « réponse hors de la doc » pour l'analyse d'erreurs. | B |

## Remarques de la relecture (sans correction)

Relecture de Q01–Q20 par B le 09/12 : les 20 réponses ont été réexécutées sur `toolz` 1.2.0 et sont justes ;
les 20 extraits `contient` figurent bien dans la doc du symbole cité.

- Q10, Q12, Q13, Q14, Q16, Q18, Q19 : la doc du symbole ne décrit pas le comportement demandé (exception ou cas
  limite : `first` sur un itérable vide, `take`/`drop` au-delà de la fin, `sliding_window` trop court, `nth`
  négatif sur un itérateur, `peek` sur un itérateur vide, jointure interne par défaut). La preuve renvoie à la
  première ligne de la doc. Les réponses sont justes, mais elles demandent de raisonner au-delà des sources :
  un système qui refuse quand la doc est muette peut échouer sur ces questions. Gardées telles quelles (décision
  de B), à suivre dans l'analyse d'erreurs.
