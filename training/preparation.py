"""Code partagé par tous les scripts d'entraînement."""
import os

import mlflow
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FICHIER_DONNEES = "data/crop_yield.csv"
CATEGORIES = ["area", "item"]
NOMBRES = ["year", "rainfall_mm", "pesticides_tonnes", "avg_temp"]
FEATURES = CATEGORIES + NOMBRES
CIBLE = "yield_t_ha"
PREMIERE_ANNEE_TEST = 2010
EXPERIENCE = "crop-yield-prediction"

# Dans le registre : le nom du modèle, et l'alias qui désigne la version à servir.
NOM_MODELE = "crop-yield-model"
ALIAS = "champion"

# Réglages de la RandomForest retenue. La CI et Docker entraînent ce modèle.
CONFIG_CHAMPION = {"max_depth": 20, "random_state": 42}


def configurer_mlflow():
    """Choisit où MLflow enregistre : fichier local, ou serveur si la variable existe."""
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
    mlflow.set_experiment(EXPERIENCE)


def runs_tries():
    """Runs évalués sur le test, du meilleur (plus petite MAE) au moins bon."""
    runs = mlflow.search_runs(
        # Le run autolog n'a que des métriques d'entraînement (pas de "mae") :
        # ce filtre l'écarte, car on ne compare que des scores mesurés sur le test.
        filter_string="metrics.mae > 0",
        # à MAE égale, le run le plus ancien passe en premier
        order_by=["metrics.mae ASC", "attributes.start_time ASC"],
    )
    if runs.empty:
        raise SystemExit("Aucun run : lancer d'abord python -m training.train_mlflow")
    return runs


def charger_donnees():
    return pd.read_csv(FICHIER_DONNEES)


def separer(donnees):
    """Sépare par année et non au hasard : le but réel est de prédire le futur."""
    train = donnees[donnees["year"] < PREMIERE_ANNEE_TEST]
    test = donnees[donnees["year"] >= PREMIERE_ANNEE_TEST]
    return train[FEATURES], test[FEATURES], train[CIBLE], test[CIBLE]


def creer_pipeline(modele):
    """Préparation + modèle en un seul objet : l'API envoie des valeurs brutes."""
    preparation = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORIES),
        ("num", StandardScaler(), NOMBRES),
    ])
    return Pipeline([("prep", preparation), ("model", modele)])


def evaluer(pipeline, X_test, y_test):
    predictions = pipeline.predict(X_test)
    return {
        "mae": mean_absolute_error(y_test, predictions),
        "rmse": root_mean_squared_error(y_test, predictions),
        "r2": r2_score(y_test, predictions),
    }
