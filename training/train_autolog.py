"""Un run avec autolog : MLflow enregistre tout seul paramètres, métriques et modèle.

Usage (depuis la racine du projet) : python -m training.train_autolog
"""
import mlflow
from sklearn.linear_model import Ridge

from training.preparation import (
    charger_donnees, configurer_mlflow, creer_pipeline, separer,
)

configurer_mlflow()
# le format par défaut de MLflow 3 peut refuser certains modèles scikit-learn
mlflow.sklearn.autolog(serialization_format="cloudpickle")

X_train, _, y_train, _ = separer(charger_donnees())

# Limite d'autolog : ses métriques (training_...) sont mesurées sur le train,
# donc trop optimistes. Pour choisir un modèle, voir train_mlflow.py.
with mlflow.start_run(run_name="autolog-ridge") as run:
    creer_pipeline(Ridge()).fit(X_train, y_train)

metriques = mlflow.get_run(run.info.run_id).data.metrics
for nom, valeur in metriques.items():
    print(f"{nom} : {valeur:.3f}")
