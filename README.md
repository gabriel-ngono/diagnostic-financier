# Diagnostic financier

Vérifiez un business plan avant de le présenter à la banque : l'outil relit le document, refait chaque calcul et montre les lignes qui ne tombent pas juste.

**Essayer en ligne : https://diagnostic-financier-fde.netlify.app** (gratuit, sans compte, un exemple est fourni)

![Page d'accueil](docs/captures/accueil.png)

## Ce que fait l'outil

- Il lit un document **PDF, Word, Excel, CSV ou texte** : tableaux, phrases et unités.
- Il **refait les calculs** : totaux, parts en %, impôt, retour sur investissement, montant demandé.
- Il signale les **contradictions** entre deux endroits du document, avec la page concernée.
- Il calcule 15 ratios financiers et applique 9 règles d'alerte.
- Il produit un **rapport Word** en français, sans jargon.

Le document reste sur l'appareil du visiteur : le moteur Python tourne directement dans le navigateur. Seul un résumé des ratios peut être transmis au responsable du site, et une case permet de le refuser.

![Résultat d'une vérification](docs/captures/resultat.png)

## Comment c'est construit

| Partie | Technologies | Dossier |
|---|---|---|
| Moteur de lecture et de calcul | Python, PyMuPDF, python-docx, openpyxl | `engine/` |
| Indicateurs, règles et seuils | fichiers JSON, chargés par le moteur | `knowledge_base/` |
| Site web | React, Vite, moteur Python exécuté dans le navigateur (Pyodide) | `web/` |
| Application locale d'origine | Streamlit, SQLite | `app.py` |

Trois choix qui comptent :

- **Des règles, pas une IA, pour juger les chiffres.** Un calcul est juste ou faux : une règle fixe donne toujours la même réponse et peut être vérifiée.
- **Les formules sont dans des fichiers JSON.** Un petit interpréteur n'accepte que des opérations autorisées, sans `eval` ni `exec`.
- **Une donnée absente n'est jamais remplacée par zéro.** Le ratio est alors « non calculable ».

## Mesure des résultats

Le moteur est mesuré sur 18 documents fictifs, écrits pour le test, qui contiennent des erreurs volontaires.

| Série | Données lues | Erreurs trouvées |
|---|---|---|
| 1re série, 8 documents | 17 / 17 | 10 / 10 |
| 2e série, 10 documents, **au premier essai** | 19 / 19 | 5 / 11 |
| 2e série, après correction du moteur | 19 / 19 | 11 / 11 |

La deuxième ligne est la plus honnête : elle montre ce que valait le moteur sur des documents qu'il n'avait jamais vus. Pour refaire la mesure :

```bash
python tests/corpus/mesurer.py
python tests/corpus/mesurer.py attendus2.json
```

73 tests automatiques couvrent le moteur et 16 couvrent le site.

## Lancer le projet

Site web :

```bash
cd web
npm install
npm run dev      # http://127.0.0.1:8521
npm test
```

Application locale (Python 3.10 ou plus) :

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate    macOS et Linux : source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
pytest -q
```

Réglages en ligne, à donner par variable d'environnement et jamais dans le code : `ADMIN_PASSWORD` (espace d'administration, fermé sans mot de passe) et `API_EN_PAUSE` (arrêt d'urgence).

## Limites

- Les PDF scannés ne sont pas lus : il faut un PDF qui contient du texte.
- Les documents de test sont fictifs. L'outil n'a pas encore été mesuré sur un grand nombre de vrais dossiers.
- Les seuils sont généraux, pas adaptés à chaque secteur. L'outil aide à relire un document, il ne remplace pas un expert-comptable.

## Auteur

Gabriel Ngono, élève ingénieur à l'ESEO. [LinkedIn](https://www.linkedin.com/in/gabriel-ngono)
