# Corrections issues de la vérification croisée

Chaque ligne : identifiant, problème relevé, correction apportée, qui l'a relevé ou décidé.
Les réponses ont été vérifiées en exécutant `toolz` 1.2.0.

| id | Problème | Correction | Relevé par |
|---|---|---|---|
| Q18 | La réponse annonçait une `ValueError` pour `toolz.nth(-1, [10, 20, 30])`. Sur une liste, `nth` indexe directement et renvoie 30 sans erreur. La `ValueError` (levée par `itertools.islice`) n'apparaît que sur un itérateur. | Question réécrite avec `toolz.nth(-1, iter([10, 20, 30]))`. La réponse précise que sur une liste le résultat est 30. | B |
| Q17 | Pour `toolz.memoize` appelée avec une liste, la réponse citait le message « unhashable type ». L'exception est bien une `TypeError`, mais son message est « Arguments to memoized function must be hashable ». | Message corrigé dans `reponse_attendue`. | B |
