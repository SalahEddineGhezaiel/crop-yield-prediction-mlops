# Prédiction du rendement agricole : projet MLOps

Prédire le rendement d'une culture (en tonnes par hectare) à partir du pays, de la
culture, de l'année, de la pluie, des pesticides et de la température.

Données : [Crop Yield Prediction Dataset](https://www.kaggle.com/datasets/patelris/crop-yield-prediction-dataset)
(Kaggle, sources FAO et Banque mondiale), fichier `data/raw/yield_df.csv`.

## Chaîne complète

```mermaid
flowchart TD
    subgraph poste["Sur notre poste"]
        direction TB
        brut["data/raw/yield_df.csv"] -->|generate_data.py| propre["data/crop_yield.csv"]
        propre -->|3 essais| runs["Runs MLflow"]
        runs -->|meilleur essai| registre["Registre MLflow<br/>crop-yield-model @champion"]
        registre -->|exporter_modele| modele["api/model/"]
        modele --> api["API FastAPI<br/>/health et /predict"]
        api --> image["Image Docker"]
        registre -->|chargé au démarrage| compose["Docker Compose<br/>API + MLflow"]
        image -->|chargée à la main| k8s["Kubernetes (bonus)<br/>2 Pods sur Minikube"]
    end

    push["git push"] --> actions["GitHub Actions<br/>entraînement, tests, image"]
    push -->|webhook| jenkins["Jenkins<br/>entraînement, tests, image"]
    actions -->|develop seulement| ghcr1["GHCR salaheddineghezaiel<br/>latest et SHA du commit"]
    jenkins -->|develop seulement| ghcr2["GHCR abderrahmen-attia<br/>jenkins-numéro du build"]
```

GitHub Actions et Jenkins font le même travail, chacun de son côté : ils réentraînent le modèle retenu
(`python -m ci.entrainer_ci`), car `api/model/` n'est pas dans Git. Le déploiement sur Kubernetes se fait
à la main.

## Résultats

Scores sur le test (2010 et après), un run MLflow par essai :

| Essai | MAE (t/ha) | RMSE (t/ha) | R² |
|---|---|---|---|
| **Forêt, `max_depth=20` (retenue)** | **1,18** | **2,32** | **0,93** |
| Forêt, `max_depth=10` | 1,77 | 2,89 | 0,89 |
| Ridge | 3,19 | 4,75 | 0,70 |

Limite : répéter simplement le dernier rendement connu du même pays et de la même culture fait un peu
mieux (MAE 1,01). Explications et choix des métriques : [docs/REFLEXION.md](docs/REFLEXION.md).

## Structure du dépôt

| Dossier | Contenu |
|---|---|
| `data/` | données brutes, script de nettoyage et données propres |
| `notebooks/` | exploration des données et premier modèle |
| `training/` | essais suivis dans MLflow et code partagé (`preparation.py`) |
| `registry/` | registre MLflow : enregistrer, charger, exporter, revenir en arrière |
| `api/` | API FastAPI (`api/model/` est généré, pas dans Git) |
| `tests/` | tests de l'API et du modèle |
| `ci/` | entraînement du modèle retenu, utilisé par les deux pipelines |
| `docker/` | Dockerfile de l'API, Compose API + MLflow |
| `.github/workflows/` | pipeline GitHub Actions |
| `jenkins/` | serveur Jenkins dans Docker (le pipeline est dans `Jenkinsfile`, à la racine) |
| `k8s/` | manifestes Kubernetes (bonus) |
| `docs/` | conception, avancement et réflexion sur le modèle |

## Qui a fait quoi

| Membre | Parties |
|---|---|
| Salah Eddine Ghezaiel | données, modèle, MLflow, registre, API, tests |
| Abderrahmen Attia | Docker, GitHub Actions, GHCR, Jenkins, Kubernetes |

## Installer

Il faut Git et Python 3.13. Dans PowerShell :

```powershell
git clone https://github.com/SalahEddineGhezaiel/crop-yield-prediction-mlops.git
cd crop-yield-prediction-mlops
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
```

Toutes les commandes suivantes se lancent depuis la racine du projet, avec le venv activé.

## Préparer les données et entraîner

```powershell
python data/generate_data.py    # crée data/crop_yield.csv
python -m ci.entrainer_ci       # affiche MAE, RMSE, R² et crée api/model/
```

Le modèle apprend sur les années avant 2010 et il est évalué sur 2010 et après.
Cela suffit pour lancer l'API et les tests. Les deux parties suivantes concernent MLflow.

## Comparer les essais (MLflow)

```powershell
python -m training.train_mlflow     # 3 essais : Ridge et deux forêts
python -m training.train_autolog    # un run avec autolog
python -m training.lire_runs        # tableau des essais, du meilleur au moins bon
mlflow ui --backend-store-uri sqlite:///mlflow.db    # http://localhost:5000
```

Les runs restent sur la machine (`mlflow.db` et `mlruns/` ne sont pas dans Git).

## Utiliser le registre

Il faut d'abord les essais ci-dessus. Le modèle s'appelle `crop-yield-model` ; l'alias `champion`
désigne la version à servir.

```powershell
python -m registry.register_model       # meilleur run -> registre, alias champion
python -m registry.load_champion        # une prédiction avec le champion
python -m registry.charger_modele       # une prédiction avec le modèle du meilleur run
python -m registry.enregistrer_local    # réentraîne et enregistre une nouvelle version championne
python -m registry.deplacer_alias       # démo de rollback : autre modèle, puis retour
python -m registry.exporter_modele      # copie le champion dans api/model/
```

`python -m registry.enregistrer_modele` fait comme `enregistrer_local`, mais dans un serveur MLflow
démarré sur http://localhost:5000.

## Lancer l'API

```powershell
uvicorn api.app:app --port 8000
```

Puis ouvrir http://localhost:8000/docs. L'API charge le modèle au démarrage : la relancer après un
changement de modèle.

Par défaut, elle lit `api/model/`. Pour lire directement le champion du registre :

```powershell
$env:MODEL_URI="models:/crop-yield-model@champion"
uvicorn api.app:app --port 8000
Remove-Item Env:MODEL_URI    # après l'arrêt de l'API : retour à api/model/
```

## Tester

Le modèle doit exister (`python -m ci.entrainer_ci`), car l'API le charge au démarrage.

```powershell
python -m pytest tests -v
```

## Docker

Toutes les commandes se lancent depuis la racine du projet.

### API seule (modèle inclus dans l'image)
```powershell
python -m ci.entrainer_ci
docker build -f docker/Dockerfile -t crop-yield-api:1.0 .
docker run --rm -p 8000:8000 crop-yield-api:1.0
```

### API + MLflow avec Compose
```powershell
docker compose -f docker/docker-compose.yml up -d --build
```
Au premier démarrage seulement, le serveur MLflow est vide et l'API redémarre en boucle.
Enregistrer le champion une fois :
```powershell
python -m registry.enregistrer_modele
```
Arrêt : `docker compose -f docker/docker-compose.yml down`
(ajouter `-v` efface aussi le registre).


## CI/CD (GitHub Actions)

Le fichier `.github/workflows/ci.yml` se lance à chaque push sur `develop` ou `projet-*`,
et à chaque pull request vers `develop`.

1. `tests` : installe les bibliothèques, entraîne le modèle, lance pytest.
2. `image` : seulement si les tests passent, construit l'image Docker.
   Sur `develop` uniquement, elle est publiée sur GHCR (étiquettes `latest` et SHA du commit).

Récupérer l'image publiée (dépôt privé : il faut un jeton GitHub classic avec `read:packages`,
à saisir quand Docker le demande, jamais dans un fichier) :

```powershell
docker login ghcr.io -u VOTRE_COMPTE   # par exemple : docker login ghcr.io -u abderrahmen-attia
docker pull ghcr.io/salaheddineghezaiel/crop-yield-api:latest
docker run --rm -p 8000:8000 ghcr.io/salaheddineghezaiel/crop-yield-api:latest
```


## CI/CD (Jenkins)

Le `Jenkinsfile` fait le même travail que GitHub Actions, avec un Jenkins qui tourne sur notre poste :
Installer, Entrainer, Tests (rapport junit), Image Docker, Publier sur GHCR.
La publication a lieu sur `develop` uniquement, sous le nom
`ghcr.io/abderrahmen-attia/crop-yield-api:jenkins-<numéro du build>`.

Démarrer Jenkins (Docker Desktop lancé), puis ouvrir http://localhost:8080 :

```powershell
docker compose -f jenkins/docker-compose.yml up -d --build
```

À configurer une fois dans Jenkins :

- un identifiant « Username with password » d'ID `github-pat` (jeton GitHub classic, `repo` et `write:packages`),
  saisi dans Jenkins seulement, jamais dans un fichier ;
- un job « Multibranch Pipeline » sur ce dépôt : « Discover branches » sur « All branches »,
  filtre `develop projet-*`.

Déclenchement par push : ouvrir un tunnel, puis le propriétaire du dépôt ajoute le webhook
`https://VOTRE-DOMAINE.ngrok-free.dev/github-webhook/` (barre oblique finale obligatoire).

```powershell
ngrok http 8080 --url https://VOTRE-DOMAINE.ngrok-free.dev
```

Après usage : arrêter ngrok (Ctrl+C), puis `docker compose -f jenkins/docker-compose.yml down`
(sans `-v`, qui effacerait la configuration de Jenkins).

## Kubernetes (bonus)

Les manifestes sont dans `k8s/` : un ConfigMap (`MODEL_URI=api/model`), un Deployment
(2 répliques, sondes sur `/health`, mise à jour progressive) et un Service NodePort.
Il faut Docker Desktop, kubectl et Minikube.

```powershell
python -m ci.entrainer_ci
docker build -f docker/Dockerfile -t crop-yield-api:1.0 .
minikube start --driver=docker --cpus=2 --memory=3072
minikube image load crop-yield-api:1.0
kubectl create namespace crop-yield
kubectl config set-context --current --namespace=crop-yield
kubectl apply -f k8s/
kubectl rollout status deployment/crop-yield-api
minikube service crop-yield-api -n crop-yield --url   # laisser ce terminal ouvert
```

L'adresse affichée donne accès à `/health`, `/predict` et `/docs`.

Mise à jour sans coupure : créer l'image 2.0 (`docker tag crop-yield-api:1.0 crop-yield-api:2.0`),
la charger (`minikube image load crop-yield-api:2.0`), écrire `2.0` dans `k8s/deployment.yaml`,
puis `kubectl apply -f k8s/deployment.yaml`.

Retour arrière : `kubectl rollout undo deployment/crop-yield-api`, puis remettre l'ancienne version
dans `k8s/deployment.yaml`.

Arrêt : `minikube stop`.