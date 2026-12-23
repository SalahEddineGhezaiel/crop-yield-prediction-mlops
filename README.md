# Prédiction du rendement agricole : projet MLOps

Prédire le rendement d'une culture (en tonnes par hectare) à partir du pays, de la
culture, de l'année, de la pluie, des pesticides et de la température.

Données : [Crop Yield Prediction Dataset](https://www.kaggle.com/datasets/patelris/crop-yield-prediction-dataset)
(Kaggle, sources FAO et Banque mondiale), fichier `data/raw/yield_df.csv`.

## Installer

Python 3.13, dans PowerShell, depuis la racine du projet :

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
```

## Préparer les données et entraîner

```powershell
python data/generate_data.py    # crée data/crop_yield.csv
python -m ci.entrainer_ci       # affiche MAE, RMSE, R² et crée api/model/
```

Le modèle apprend sur les années avant 2010 et il est évalué sur 2010 et après.

## Lancer l'API

```powershell
uvicorn api.app:app --port 8000
```

Puis ouvrir http://localhost:8000/docs. Relancer l'API après un nouvel entraînement.

## Tester

Le modèle doit exister (`python -m ci.entrainer_ci`), car l'API le charge au démarrage.

```powershell
python -m pytest tests -v
```
