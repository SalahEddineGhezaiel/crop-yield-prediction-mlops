"""Compare trois essais : un run MLflow par essai (paramètres, métriques, modèle).

Usage (depuis la racine du projet) : python -m training.train_mlflow
"""
import mlflow
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

from training.preparation import (
    charger_donnees, configurer_mlflow, creer_pipeline, evaluer, separer,
)

# (nom du run, classe du modèle, réglages)
ESSAIS = [
    ("ridge", Ridge, {"alpha": 1.0, "random_state": 42}),
    ("foret-profondeur-10", RandomForestRegressor, {"max_depth": 10, "random_state": 42}),
    ("foret-profondeur-20", RandomForestRegressor, {"max_depth": 20, "random_state": 42}),
]

configurer_mlflow()
X_train, X_test, y_train, y_test = separer(charger_donnees())

for nom, classe, reglages in ESSAIS:
    with mlflow.start_run(run_name=nom):
        pipeline = creer_pipeline(classe(**reglages))
        pipeline.fit(X_train, y_train)
        metriques = evaluer(pipeline, X_test, y_test)

        mlflow.log_params({"modele": classe.__name__, **reglages})
        mlflow.sklearn.log_model(
            pipeline,
            name="model",
            # le format par défaut de MLflow 3 peut refuser les forêts scikit-learn
            serialization_format="cloudpickle",
            pip_requirements="requirements.txt",
        )
        # En dernier : un run qui a une MAE a donc forcément son modèle.
        mlflow.log_metrics(metriques)
    print(f"{nom} : MAE {metriques['mae']:.2f}, "
          f"RMSE {metriques['rmse']:.2f}, R2 {metriques['r2']:.2f}")
