"""Met le modèle du meilleur run dans le registre, avec l'alias champion.

Usage (depuis la racine du projet) : python -m registry.register_model
"""
import mlflow
from mlflow import MlflowClient

from training.preparation import ALIAS, NOM_MODELE, configurer_mlflow, runs_tries

configurer_mlflow()
meilleur = runs_tries().iloc[0]

version = mlflow.register_model(f"runs:/{meilleur['run_id']}/model", NOM_MODELE).version
MlflowClient().set_registered_model_alias(NOM_MODELE, ALIAS, version)

print(f"Meilleur run : {meilleur['tags.mlflow.runName']} (MAE {meilleur['metrics.mae']:.2f} t/ha)")
print(f"{NOM_MODELE} version {version} est maintenant @{ALIAS}")
