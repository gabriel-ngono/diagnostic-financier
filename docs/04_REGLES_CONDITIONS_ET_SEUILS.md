# Règles, conditions et seuils

Le fichier `knowledge_base/rules.json` contient les règles éditables.

## Structure d'une règle
- identifiant stable ;
- nom et catégorie ;
- condition logique ;
- champs nécessaires ;
- preuve à conserver ;
- interprétation ;
- recommandations ;
- seuil et statut du seuil (comptable, comparatif ou indicatif) ;
- contrôles anti-faux positifs.

## Exemple de condition
`CURRENT_RATIO is not null AND CURRENT_RATIO < 1.0`

Cette règle ne doit pas se déclencher si le ratio n'est pas calculable. Une donnée absente ne doit jamais provoquer une alerte de liquidité : elle produit plutôt un constat de qualité des données.

## Statut des seuils
- `accounting_sign` : seuil fondé sur le signe (ex. résultat négatif).
- `comparative` : comparaison à une période homogène.
- `indicative` : repère générique à contextualiser.
- `sector_calibrated` : seuil calibré sur un secteur et un échantillon documentés.

Aucun seuil universel ne doit être appliqué sans avertissement. Les seuils 1,0 ; 0,20 ; 10 % et 2,0 du catalogue sont des repères de départ, pas des normes.
