# Diagnostic financier

Vous préparez un business plan pour la banque ? Ce site relit votre document, refait les calculs et vous montre les lignes qui ne tombent pas juste.

[Essayer le site](https://diagnostic-financier-fde.netlify.app) (gratuit, sans compte, avec un exemple déjà prêt)

![Page d'accueil du site](docs/captures/accueil.png)

## Ce qu'il fait

Vous déposez un fichier PDF, Word, Excel, CSV ou texte. Le site lit les tableaux et les phrases, puis recalcule les totaux, les pourcentages, l'impôt, le retour sur investissement et le montant demandé. Si deux endroits du document se contredisent, il vous dit à quelle page regarder.

Il calcule aussi 15 ratios, comme la marge, la trésorerie ou l'endettement, et vous prévient quand l'un d'eux mérite votre attention. À la fin, vous pouvez télécharger un rapport Word écrit sans jargon.

Votre document reste sur votre appareil. Seul un résumé des ratios peut m'être envoyé, et une case vous permet de refuser.

![Résultat d'une vérification](docs/captures/resultat.png)

## Pourquoi l'IA ne fait pas les calculs

Une addition est juste ou fausse. Avec une règle fixe, la réponse est toujours la même et chacun peut la vérifier. Et quand un chiffre manque dans le document, le site affiche « non calculable » au lieu de faire comme s'il valait zéro.

Les calculs sont écrits en Python et tournent directement dans le navigateur. Les pages sont faites avec React.

## Ce que ça donne

Le site a relu 18 documents inventés, avec des erreurs glissées exprès. Sur les 8 premiers, il a trouvé les 10 erreurs. Sur les 10 suivants, qu'il n'avait jamais vus, il a bien lu les 19 chiffres attendus mais n'a repéré que 5 erreurs sur 11. Ces ratés ont servi à l'améliorer : il trouve maintenant les 11.

## Ce qu'il ne sait pas encore faire

Il ne lit pas les PDF scannés, qui sont de simples photos. Ses seuils d'alerte sont les mêmes pour tous les métiers. Il lui manque aussi beaucoup de vrais dossiers pour savoir ce qu'il vaut au quotidien. Il aide à se relire, mais ne remplace pas un expert-comptable.

Gabriel Ngono, élève ingénieur à l'ESEO. Vous pouvez m'écrire sur [LinkedIn](https://www.linkedin.com/in/gabriel-ngono).
