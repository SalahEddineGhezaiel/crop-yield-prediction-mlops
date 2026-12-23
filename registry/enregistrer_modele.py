"""Comme enregistrer_local.py, mais dans le serveur MLflow (il doit être démarré).

Usage (depuis la racine du projet) : python -m registry.enregistrer_modele
"""
from registry.enregistrer_local import entrainer_et_enregistrer

entrainer_et_enregistrer("http://localhost:5000")
