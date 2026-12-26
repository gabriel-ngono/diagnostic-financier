# Feuille de route recommandée

## FDE 1.x — socle
- extraction et saisie assistée ;
- dictionnaire de données ;
- ratios de base ;
- règles génériques ;
- rapport traçable.

## FDE 2.0 — moteur piloté par configuration
**Socle initial livré en FDE 1.2 :** chargement de `metrics.json` et `rules.json`, calculs dynamiques et évaluateur de conditions sécurisé (sans exécution arbitraire de code).
**Reste à compléter :**
- chargement dynamique des plans d'action et du scoring dans toutes les vues ;
- validation de schéma stricte et versionnement/migration des catalogues ;
- moteur de provenance page/cellule ;
- gestion des périodes multi-annuelles ;
- comparaison réel/budget/prévision ;
- cas particuliers et indicateurs de confiance ;
- tests automatiques du catalogue.

## FDE 2.5 — analyse avancée
- tableaux de flux de trésorerie ;
- CAF, EBITDA, dette nette, DSCR, DSO, DIO, DPO ;
- analyse des variations et décomposition des marges ;
- scénarios central, optimiste et dégradé ;
- prévisions avec hypothèses explicites.

## FDE 3.0 — couverture métier
- profils sectoriels paramétrables ;
- référentiels comptables configurables ;
- OCR avec validation humaine ;
- benchmarks sectoriels issus de sources licenciées et datées ;
- rapports professionnels et workflow de revue.

Ne pas activer les benchmarks ou seuils sectoriels sans source, taille d'échantillon, date et méthodologie documentées.
