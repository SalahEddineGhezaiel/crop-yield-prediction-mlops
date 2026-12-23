"""Entraîne le modèle retenu et l'enregistre comme champion dans mlflow.db (sans serveur).

Usage (depuis la racine du projet) : python -m registry.enregistrer_local
"""
import mlflow
from mlflow import MlflowClient
from sklearn.ensemble import RandomForestRegressor

from training.preparation import (
    ALIAS, CONFIG_CHAMPION, EXPERIENCE, NOM_MODELE,
    charger_donnees, creer_pipeline, evaluer, separer,
)


def entrainer_et_enregistrer(adresse):
    """Entraîne CONFIG_CHAMPION, l'ajoute au registre de cette adresse et le nomme champion."""
    mlflow.set_tracking_uri(adresse)
    mlflow.set_experiment(EXPERIENCE)
    X_train, X_test, y_train, y_test = separer(charger_donnees())

    with mlflow.start_run(run_name="entrainement-registre"):
        pipeline = creer_pipeline(RandomForestRegressor(**CONFIG_CHAMPION))
        pipeline.fit(X_train, y_train)
        metriques = evaluer(pipeline, X_test, y_test)

        mlflow.log_params({"modele": "RandomForestRegressor", **CONFIG_CHAMPION})
        modele = mlflow.sklearn.log_model(
            pipeline,
            name="model",
            registered_model_name=NOM_MODELE,  # crée une nouvelle version dans le registre
            # le format par défaut de MLflow 3 peut refuser les forêts scikit-learn
            serialization_format="cloudpickle",
            pip_requirements="requirements.txt",
        )
        mlflow.log_metrics(metriques)

    version = modele.registered_model_version
    MlflowClient().set_registered_model_alias(NOM_MODELE, ALIAS, version)
    print(f"MAE {metriques['mae']:.2f}, RMSE {metriques['rmse']:.2f}, R2 {metriques['r2']:.2f}")
    print(f"{NOM_MODELE} version {version} est maintenant @{ALIAS} dans {adresse}")


# Ne s'exécute pas quand enregistrer_modele.py importe la fonction.
if __name__ == "__main__":
    entrainer_et_enregistrer("sqlite:///mlflow.db")
