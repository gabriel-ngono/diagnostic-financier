# Catalogue des indicateurs et formules

Le catalogue machine est `knowledge_base/metrics.json`. Il décrit les prérequis, formules, interprétations et précautions.

## Règles de calcul
- Les montants doivent être dans la même devise et le même périmètre.
- Les ratios de période doivent utiliser des données de la même période.
- Pour ROE et ROA, préférer les valeurs moyennes début/fin de période.
- Ne pas remplacer un dénominateur nul par une valeur arbitraire : retourner `non calculable`.
- Conserver les valeurs non arrondies en interne ; arrondir uniquement à l'affichage.
- Chaque résultat doit stocker formule, valeurs d'entrée, unités, période et provenance.

## Formules fondamentales
| Indicateur | Formule |
|---|---|
| Croissance CA | (CA N / CA N-1 - 1) × 100 |
| Marge brute | Marge brute / CA × 100 |
| Marge opérationnelle | Résultat opérationnel / CA × 100 |
| Marge nette | Résultat net / CA × 100 |
| Liquidité générale | Actif circulant / Dettes court terme |
| Liquidité réduite | (Actif circulant - Stocks) / Dettes court terme |
| Liquidité immédiate | Trésorerie disponible / Dettes court terme |
| Autonomie financière | Capitaux propres / Total actif × 100 |
| Gearing | Dette financière / Capitaux propres (cas négatif à traiter à part) |
| Couverture des intérêts | Résultat opérationnel / Charges d'intérêts |
| FRNG | Ressources stables - Emplois stables |
| BFR simplifié | Stocks + Créances clients - Dettes fournisseurs |

Depuis FDE 1.2, les formules de `metrics.json` sont chargées et évaluées par le moteur via un interpréteur sécurisé. Les indicateurs restent soumis aux précautions ci-dessus : une formule exécutable n'est pas automatiquement une définition comptable validée. Les cas non standards (capitaux propres nuls/négatifs, données manquantes, dénominateur nul) doivent rester non calculables ou être traités explicitement.
