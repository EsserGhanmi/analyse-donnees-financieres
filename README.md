# Analyse de données financières

Petit projet Python pour analyser l'historique boursier d'une action a partir d'un fichier CSV.

Le script calcule :

- la variation journaliere en pourcentage ;
- le rendement moyen sur la periode ;
- une moyenne mobile configurable ;
- une visualisation de la tendance du cours de cloture.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Utilisation rapide

```bash
python src/analyse_financiere.py --input data/prix_exemple.csv --window 5
```

Les resultats sont crees dans le dossier `outputs/` :

- `analyse_financiere.csv` : donnees enrichies avec variation journaliere et moyenne mobile ;
- `resume.json` : metriques principales ;
- `tendance.png` : graphique du cours et de la moyenne mobile.

## Format du fichier CSV

Le fichier d'entree doit contenir au minimum ces colonnes :

```csv
Date,Close
2026-01-02,100.50
2026-01-05,101.20
```

La colonne `Date` doit etre lisible comme une date, et `Close` doit contenir le cours de cloture.

## Lancer les tests

```bash
pytest
```

