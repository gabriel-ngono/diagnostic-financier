# FDE — Pack de connaissance financière

Ce dossier complète le prototype FDE 1.0 avec une première base de connaissance structurée.

## Où se trouvent les éléments ?
- `knowledge_base/data_dictionary.json` : définition des champs et sources attendues.
- `knowledge_base/metrics.json` : indicateurs, formules, prérequis, interprétations et précautions.
- `knowledge_base/rules.json` : conditions de détection, seuils, preuves, faux positifs et recommandations.
- `knowledge_base/scoring.json` : méthode de priorisation et niveau de confiance.
- `knowledge_base/interpretation.json` : règles de restitution du diagnostic.
- `knowledge_base/action_plans.json` : plans d'action structurés.
- `knowledge_base/example_case.json` : jeu de données fictif pour les tests.
- `docs/` : documentation détaillée pour les développeurs et la validation métier.

## Point technique important
Depuis FDE 1.2, `engine/calculations.py` charge les indicateurs de `metrics.json` et `engine/detection.py` évalue les règles de `rules.json` via un interpréteur d’expressions sécurisé. Les catalogues sont donc effectivement utilisés pour ces deux fonctions. Les autres composants (provenance documentaire complète, secteurs, prévisions et sécurité) restent à développer. Ne pas supposer que modifier un JSON modifie déjà le comportement de l'application.

## Règle de prudence
Les seuils sont indicatifs. Ils doivent être validés par secteur, taille, modèle économique, référentiel comptable et contexte. Les fichiers ne remplacent pas une revue par un professionnel.

Consulter aussi `docs/10_REGISTRE_DES_FAILLES_ET_CORRECTIONS.md` pour le suivi des faiblesses et critères d’acceptation.
