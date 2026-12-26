# Plan de tests et validation métier

## Tests unitaires
- chaque formule : cas normal, zéro, négatif, valeur manquante ;
- période N et N-1 non comparable ;
- capitaux propres nuls ou négatifs ;
- dénominateur nul ;
- arrondis et précision ;
- unités et devises incohérentes.

## Tests de règles
- déclenchement juste sous le seuil ;
- non-déclenchement exactement au seuil si opérateur strict ;
- non-déclenchement si une donnée requise manque ;
- preuve complète et traçable ;
- contrôles anti-faux positifs.

## Tests de bout en bout
Créer des jeux de données synthétiques :
1. entreprise saine ;
2. tension de trésorerie ;
3. rentabilité négative ;
4. dette élevée ;
5. données incomplètes ;
6. entreprise saisonnière ;
7. capitaux propres négatifs ;
8. forte croissance avec BFR qui augmente.

## Validation métier
Chaque règle doit être relue par un professionnel de la finance/comptabilité avant utilisation réelle. Documenter les référentiels (PCG, IFRS, etc.), secteurs, dates d'effet, sources et justification des seuils. Toute modification du catalogue doit déclencher les tests de non-régression.
