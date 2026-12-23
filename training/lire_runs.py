"""Affiche les runs triés par MAE de test, puis le meilleur.

Usage (depuis la racine du projet) : python -m training.lire_runs
"""
import mlflow

from training.preparation import configurer_mlflow

configurer_mlflow()

# Le run autolog n'a que des métriques d'entraînement (pas de "mae") :
# ce filtre l'écarte, car on ne compare que des scores mesurés sur le test.
runs = mlflow.search_runs(filter_string="metrics.mae > 0", order_by=["metrics.mae ASC"])
if runs.empty:
    raise SystemExit("Aucun run : lancer d'abord python -m training.train_mlflow")

colonnes = {
    "tags.mlflow.runName": "essai",
    "params.modele": "modele",
    "params.alpha": "alpha",
    "params.max_depth": "max_depth",
    "metrics.mae": "MAE",
    "metrics.rmse": "RMSE",
    "metrics.r2": "R2",
    "run_id": "run_id",
}
tableau = runs[list(colonnes)].rename(columns=colonnes)
print(tableau.to_string(index=False, na_rep="-", float_format="{:.3f}".format))

meilleur = tableau.iloc[0]
print(f"\nMeilleur essai : {meilleur['essai']} (MAE {meilleur['MAE']:.2f} t/ha)")
