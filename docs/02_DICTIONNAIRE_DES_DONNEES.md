# Dictionnaire des données financières

Le fichier machine `knowledge_base/data_dictionary.json` constitue le catalogue de référence des champs.

## Métadonnées obligatoires pour chaque donnée
- clé normalisée ;
- libellé original ;
- valeur et unité ;
- devise ;
- période de début et de fin, ou date de clôture ;
- entité et périmètre ;
- source (document, page, feuille, cellule) ;
- méthode d'obtention (saisie, extraction, calcul, estimation) ;
- niveau de confiance ;
- statut de validation et éventuelle correction utilisateur.

## Contrôles de qualité à implémenter
- devise et unité homogènes ;
- périodes comparables ;
- signe cohérent (charges/produits) ;
- bilan équilibré : total actif = total passif, selon données disponibles ;
- sous-totaux cohérents avec leurs composants ;
- absence de doublons de documents et de lignes ;
- aucune conversion implicite non documentée ;
- valeur manquante distincte de zéro.

## Champs calculés
Les valeurs telles que marge brute, capitaux propres moyens ou ressources stables doivent porter `method=calculated` et conserver la formule, les entrées et les références sources.
