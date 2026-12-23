"""Nettoie le fichier brut de Kaggle et crée data/crop_yield.csv.

Usage (depuis la racine du projet) : python data/generate_data.py
"""
import pandas as pd

FICHIER_BRUT = "data/raw/yield_df.csv"
FICHIER_PROPRE = "data/crop_yield.csv"
CLE = ["area", "item", "year"]

# index_col=0 : la première colonne n'est qu'un numéro de ligne
donnees = pd.read_csv(FICHIER_BRUT, index_col=0)
print(f"Lignes avant nettoyage : {len(donnees)}")

donnees = donnees.rename(columns={
    "Area": "area",
    "Item": "item",
    "Year": "year",
    "average_rain_fall_mm_per_year": "rainfall_mm",
    "hg/ha_yield": "yield_t_ha",
})
donnees["yield_t_ha"] = donnees["yield_t_ha"] / 10_000  # hg/ha -> t/ha

# Une seule ligne par (pays, culture, année) : des lignes presque identiques
# dans le train et le test donneraient un score trop optimiste (fuite de données).
donnees = donnees.groupby(CLE, as_index=False).mean()
donnees = donnees[CLE + ["rainfall_mm", "pesticides_tonnes", "avg_temp", "yield_t_ha"]]

doublons = donnees.duplicated(CLE).sum()
if doublons or donnees.isna().any().any():
    raise SystemExit(f"Données invalides : {doublons} doublons ou valeurs manquantes")

# 4 décimales : évite les nombres comme 3.6613000000000002 dans le CSV
donnees.round(4).to_csv(FICHIER_PROPRE, index=False)
print(f"Lignes après nettoyage : {len(donnees)}")
print(f"Doublons (area, item, year) : {doublons}")
print(f"Fichier créé : {FICHIER_PROPRE}")
