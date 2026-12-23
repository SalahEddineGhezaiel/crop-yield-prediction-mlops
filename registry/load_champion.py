"""Charge le modèle par son alias champion et fait une prédiction.

Usage (depuis la racine du projet) : python -m registry.load_champion
"""
import mlflow.sklearn

from training.preparation import (
    ALIAS, CIBLE, FEATURES, NOM_MODELE, charger_donnees, configurer_mlflow,
)

URI_CHAMPION = f"models:/{NOM_MODELE}@{ALIAS}"


def predire_exemple(uri):
    """Charge un modèle et prédit une ligne du test : le sorgho en Tunisie en 2013."""
    donnees = charger_donnees()
    ligne = donnees.query("area == 'Tunisia' and item == 'Sorghum' and year == 2013")
    prediction = mlflow.sklearn.load_model(uri).predict(ligne[FEATURES])[0]
    return f"Tunisia, Sorghum, 2013 : prédit {prediction:.2f} t/ha, réel {ligne[CIBLE].iloc[0]:.2f}"


# Ne s'exécute pas quand un autre script importe la fonction.
if __name__ == "__main__":
    configurer_mlflow()
    print(f"Modèle : {URI_CHAMPION}")
    print(predire_exemple(URI_CHAMPION))
