"""Tests de l'API, sans serveur. Il faut d'abord créer le modèle :
python -m ci.entrainer_ci
"""
import pytest
from fastapi.testclient import TestClient

from api.app import app

client = TestClient(app)

DEMANDE = {
    "area": "Tunisia",
    "item": "Wheat",
    "year": 2013,
    "rainfall_mm": 207,
    "pesticides_tonnes": 422.24,
    "avg_temp": 20,
}


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_prediction_valide():
    reponse = client.post("/predict", json=DEMANDE)
    assert reponse.status_code == 200
    assert reponse.json()["yield_t_ha"] > 0


@pytest.mark.parametrize("champ, valeur", [
    ("rainfall_mm", "beaucoup"),   # mauvais type
    ("pesticides_tonnes", 1e300),  # au-dessus du maximum
    ("area", "Atlantide"),         # pays inconnu
    ("item", "Chocolat"),          # culture inconnue
])
def test_demande_refusee(champ, valeur):
    reponse = client.post("/predict", json={**DEMANDE, champ: valeur})
    assert reponse.status_code == 422
