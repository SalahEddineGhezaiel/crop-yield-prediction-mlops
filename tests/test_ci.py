"""Tests du modèle entraîné. Il faut d'abord le créer :
python -m ci.entrainer_ci
"""
import mlflow.sklearn
import pytest

from training.preparation import charger_donnees, evaluer, separer


@pytest.fixture(scope="module")
def modele():
    """Chargé une seule fois ; si le chargement échoue, tous les tests échouent."""
    return mlflow.sklearn.load_model("api/model")


@pytest.fixture(scope="module")
def donnees_test():
    _, X_test, _, y_test = separer(charger_donnees())
    return X_test, y_test


def test_prediction_positive(modele, donnees_test):
    X_test, _ = donnees_test
    assert modele.predict(X_test.head(1))[0] > 0


def test_r2_suffisant(modele, donnees_test):
    # Notre modèle obtient environ 0,93. Le seuil de 0,90 laisse une petite marge,
    # mais refuse un modèle moins bon : la forêt de profondeur 10 n'a que 0,89.
    assert evaluer(modele, *donnees_test)["r2"] > 0.90
