"""Entraîne le modèle retenu et l'enregistre dans api/model/.

Usage (depuis la racine du projet) : python -m ci.entrainer_ci
"""
import shutil

import mlflow.sklearn
from sklearn.ensemble import RandomForestRegressor

from training.preparation import (
    CONFIG_CHAMPION, charger_donnees, creer_pipeline, evaluer, separer,
)

DOSSIER_MODELE = "api/model"

X_train, X_test, y_train, y_test = separer(charger_donnees())
print(f"Train : {len(X_train)} lignes, test : {len(X_test)} lignes")

pipeline = creer_pipeline(RandomForestRegressor(**CONFIG_CHAMPION))
pipeline.fit(X_train, y_train)

metriques = evaluer(pipeline, X_test, y_test)
print(f"MAE  : {metriques['mae']:.2f} t/ha")
print(f"RMSE : {metriques['rmse']:.2f} t/ha")
print(f"R2   : {metriques['r2']:.2f}")

# save_model refuse un dossier non vide
shutil.rmtree(DOSSIER_MODELE, ignore_errors=True)
mlflow.sklearn.save_model(
    pipeline,
    DOSSIER_MODELE,
    # le format par défaut de MLflow 3 peut refuser les forêts scikit-learn
    serialization_format="cloudpickle",
    # nos versions exactes, au lieu de laisser MLflow les deviner (lent)
    pip_requirements="requirements.txt",
)
print(f"Modèle enregistré dans {DOSSIER_MODELE}/")
