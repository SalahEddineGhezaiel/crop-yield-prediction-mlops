"""Déplace champion vers un autre modèle, puis revient en arrière (démo de rollback).

Usage (depuis la racine du projet) : python -m registry.deplacer_alias
Chaque lancement ajoute une version de la forêt de profondeur 10 au registre.
"""
import mlflow
from mlflow import MlflowClient

from registry.load_champion import URI_CHAMPION, predire_exemple
from training.preparation import ALIAS, NOM_MODELE, configurer_mlflow, runs_tries

AUTRE_ESSAI = "foret-profondeur-10"

configurer_mlflow()
client = MlflowClient()


def version_champion():
    return client.get_model_version_by_alias(NOM_MODELE, ALIAS).version


def afficher(moment):
    print(f"{moment} : champion = version {version_champion()} | {predire_exemple(URI_CHAMPION)}")


version_initiale = version_champion()

runs = runs_tries()
autres = runs[runs["tags.mlflow.runName"] == AUTRE_ESSAI]
if autres.empty:
    raise SystemExit(f"Run {AUTRE_ESSAI} absent : lancer python -m training.train_mlflow")
nouvelle = mlflow.register_model(f"runs:/{autres.iloc[0]['run_id']}/model", NOM_MODELE).version

afficher("Avant  ")
try:
    client.set_registered_model_alias(NOM_MODELE, ALIAS, nouvelle)
    afficher("Pendant")
finally:
    # Toujours exécuté, même après une erreur : champion revient à sa version d'origine.
    client.set_registered_model_alias(NOM_MODELE, ALIAS, version_initiale)
afficher("Après  ")
