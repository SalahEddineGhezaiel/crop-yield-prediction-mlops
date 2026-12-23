"""Charge le modèle du meilleur run (sans passer par le registre) et fait une prédiction.

Usage (depuis la racine du projet) : python -m registry.charger_modele
"""
from registry.load_champion import predire_exemple
from training.preparation import configurer_mlflow, runs_tries

configurer_mlflow()
meilleur = runs_tries().iloc[0]
uri = f"runs:/{meilleur['run_id']}/model"

print(f"Modèle : {uri} ({meilleur['tags.mlflow.runName']})")
print(predire_exemple(uri))
