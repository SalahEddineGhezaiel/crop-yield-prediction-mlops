"""Copie le champion du registre dans api/model/, le dossier lu par l'API et par Docker.

Usage (depuis la racine du projet) : python -m registry.exporter_modele
"""
import shutil

import mlflow
from mlflow import MlflowClient

from training.preparation import ALIAS, NOM_MODELE, configurer_mlflow

DOSSIER_MODELE = "api/model"

configurer_mlflow()
# Sans champion, le script s'arrête ici, avant d'effacer l'ancien modèle.
version = MlflowClient().get_model_version_by_alias(NOM_MODELE, ALIAS).version

shutil.rmtree(DOSSIER_MODELE, ignore_errors=True)
mlflow.artifacts.download_artifacts(f"models:/{NOM_MODELE}/{version}", dst_path=DOSSIER_MODELE)
print(f"{NOM_MODELE} version {version} (@{ALIAS}) copié dans {DOSSIER_MODELE}/")
