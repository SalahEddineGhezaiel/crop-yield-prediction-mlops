# DESIGN: Crop yield prediction, MLOps project

École Polytechnique de Sousse, MLOps module (teacher: Bilel Amdouni). Submission: **4 January 2027**.
The teacher's TPs (churn project) are a reference, not a script to copy.

## 1. Requirements

| # | Requirement (cahier des charges) | Points | Step |
|---|---|---|---|
| R1 | Own prediction subject, not churn; data prepared; train/test evaluation | 5 (R1-R3) | 1, 2 |
| R2 | At least two trials compared, metrics justified | | 2 |
| R3 | MLflow runs with parameters, metrics and model; best model chosen | | 2 |
| R4 | Model in the MLflow registry | 4 (R4-R6) | 3 |
| R5 | FastAPI with `/health` and `/predict`, input validation | | 1, 3 |
| R6 | API tests | | 1, 3 |
| R7 | Dockerfile for the API | 3 (R7-R8) | 4 |
| R8 | docker-compose with API + MLflow, started in one command | | 4 |
| R9 | GitHub Actions: install, train, pytest, build image | 5 (R9-R11) | 5 |
| R10 | Image published to GHCR from `develop` | | 5 |
| R11 | Equivalent Jenkinsfile, with webhook | | 6 |
| R12 | Clean repo: recommended tree, branches, README with the chain diagram, .gitignore, clean history, commits from both members, no secrets | 3 (R12-R14) | all, 7 |
| R13 | Slides, 5 min max: idea and problem, data, model and results, chain diagram, who did what | | 7 |
| R14 | Demo, 5 min: a push triggers CI/CD, the image is published, the API answers from the container | | 7 |
| B1 | Bonus Kubernetes: manifests + update without downtime | +2 | 7B |

After the demo, each member gets 3 to 5 minutes of individual questions on **all** parts.

## 2. Architecture

```
data/raw/yield_df.csv -> generate_data.py -> data/crop_yield.csv
        |
        v
training/ (trials) --> MLflow runs --> Registry: crop-yield-model @champion
                                              |
                          exporter_modele.py  |  (or loaded directly in Compose)
                                              v
                                   api/model/ --> FastAPI --> Docker image
                                                                 |
git push --> GitHub Actions --> tests --> build --> GHCR <-------+--> Kubernetes (bonus)
        \--> webhook --> Jenkins (same stages)
```

### Repo tree (recommended by the teacher, adapted names)
```
README.md  CLAUDE.md  .gitignore  .dockerignore  requirements.txt  requirements-dev.txt  Jenkinsfile
.github/workflows/ci.yml
data/        raw/yield_df.csv  generate_data.py  crop_yield.csv
notebooks/   crop_yield_model.ipynb
training/    preparation.py  train_mlflow.py  train_autolog.py  lire_runs.py
registry/    register_model.py  enregistrer_modele.py  enregistrer_local.py  deplacer_alias.py
             load_champion.py  charger_modele.py  exporter_modele.py
api/         app.py  model/ (generated, not in Git)
tests/       test_api.py  test_ci.py
ci/          entrainer_ci.py
docker/      Dockerfile  docker-compose.yml
jenkins/     Dockerfile  plugins.txt  docker-compose.yml     (Jenkins server, from TP6)
k8s/         configmap.yaml  deployment.yaml  service.yaml   (bonus)
docs/        DESIGN.md  PROGRESS.md  REFLEXION.md
```
Additions to the teacher's tree: `training/preparation.py` (shared code, avoids copying it in 5 scripts), `data/raw/` (original file), `jenkins/` (needed to run Jenkins, comes from TP6), and our 3 planning files.

### Shared names
| Thing | Value |
|---|---|
| MLflow experiment | `crop-yield-prediction` |
| Registered model / alias | `crop-yield-model` / `champion` |
| Docker image | `crop-yield-api` |
| Ports | API 8000, MLflow 5000, Jenkins 8080 |

## 3. Main decisions

**D1. Data.** Kaggle "Crop Yield Prediction Dataset" (patelris), file `yield_df.csv`, sources FAO and World Bank. Download it by hand into `data/raw/` (Kaggle needs a login). Checked on 23 Dec: 28,242 rows, no missing values, 101 countries (Tunisia included), 10 crops, years 1990 to 2013 (2003 is absent), columns `Area, Item, Year, hg/ha_yield, average_rain_fall_mm_per_year, pesticides_tonnes, avg_temp` plus an index column.

**D2. Cleaning** (`data/generate_data.py`). Drop the index column. Rename to `area, item, year, rainfall_mm, pesticides_tonnes, avg_temp, yield_t_ha`. Convert yield from hg/ha to t/ha (divide by 10,000). Keep **one row per (area, item, year)**: average the values if there are several. Checked: 28,242 rows become **13,130**. The repeated rows have the same yield and differ only in `avg_temp`. Reason: near-identical rows in both train and test would make the score look better than it is (data leakage).

**D3. Train/test split by time, not random.** Train: years before 2010. Test: 2010 and later. Reason: the real use is predicting a future year. A random split would test on years whose neighbours were seen in training. Checked: 10,775 train rows, 2,355 test rows (18%). The effect is big: RandomForest `max_depth=20` has MAE 0.43 on the raw file with a random split, but 1.19 with cleaning and the time split. 1.19 is the honest number.

**D4. Metrics.** Main metric: **MAE** (average error in t/ha, easy to explain). Also RMSE (punishes big errors) and R² (share of the variation explained). Lowest test MAE wins; if almost equal, take the simpler model.

**D5. Models.** One scikit-learn `Pipeline`: `ColumnTransformer` (one-hot encoding of `area` and `item` with `handle_unknown="ignore"`, step name `prep`, transformer name `cat`; numbers through `StandardScaler`, transformer name `num`) then the model. Without scaling, Ridge gives absurd results on this data. Trials: (1) Ridge as a simple baseline, (2) RandomForest `max_depth=10`, (3) RandomForest `max_depth=20`, all with `random_state=42` where it exists. Measured in advance (test MAE, R²): Ridge 3.19, 0.70; depth 10: 1.78, 0.89; depth 20: 1.19, 0.93 (model file about 60 MB). Step 2 should find close values. Because preparation is inside the pipeline, the API sends raw values and cannot prepare them differently.

**D6. Shared code.** `training/preparation.py` holds the feature list, `charger_donnees()`, `separer()` (D3), `creer_pipeline(...)`, `evaluer()`, `runs_tries()` (tracked runs, best MAE first), the registry names and `CONFIG_CHAMPION` (settings of the best trial). CI and Docker scripts use `CONFIG_CHAMPION`, so everything trains the same model. The model must contain only scikit-learn objects, no custom function, so the API can load it without `training/`.

**D7. The served model is the evaluated one:** trained on the train part only, so the metrics we show describe it.

**D8. API configuration by environment variables:** `MODEL_URI` (default `api/model`) and `MLFLOW_TRACKING_URI` (default `sqlite:///mlflow.db`). Same code locally, in CI, in Docker (model inside the image) and in Compose (`models:/crop-yield-model@champion`).

**D9. Input validation.** Pydantic checks types and ranges. Unknown country or crop gives 422: the allowed values are read from the loaded model (`model.named_steps["prep"].named_transformers_["cat"].categories_`), not written by hand.

**D10. `api/model/` is not in Git** (TP5 and TP6 do the same): it can be rebuilt with `python -m ci.entrainer_ci`.

**D11. Versions:** `fastapi==0.143.0`, `uvicorn==0.53.0`, `mlflow==3.17.1`, `scikit-learn==1.9.1`, `pandas==3.0.5` in `requirements.txt`; `pytest==9.2.0`, `httpx==0.28.1` in `requirements-dev.txt`. Tested together on Python 3.13. Jupyter is installed separately (`pip install jupyter`), so CI stays fast.

### Role of each registry script (all files of the teacher's tree are kept)
| File | Role |
|---|---|
| `register_model.py` | Takes the **best run** of the experiment, registers it, puts `champion` on it |
| `enregistrer_modele.py` | Trains `CONFIG_CHAMPION` and registers it as champion in the **MLflow server** (`http://localhost:5000`, Compose) |
| `enregistrer_local.py` | Same as above but in the **local** `mlflow.db`, no server needed |
| `deplacer_alias.py` | Rollback demo. Registers the run `foret-profondeur-10` as a new version, moves `champion` to it, then back to the original version (`try/finally`, so it always comes back). Prints the champion's version and one prediction before, during and after |
| `load_champion.py` | Loads the model by its **alias** and makes one prediction |
| `charger_modele.py` | Loads the model of the best **run** and makes one prediction |
| `exporter_modele.py` | Copies the champion from the registry to `api/model/` |

`enregistrer_modele.py` and `enregistrer_local.py` share one function (put it in `enregistrer_local.py`).

## 4. Plan

Steps 1 to 3: Hii. Steps 4 to 6 and 7B: teammate. Step 7A: both.
The simple version works end to end after Step 1. Target dates are a guide.

### Step 1: Simple version end to end (Hii, 24 Dec), branch `projet-modele`
**Goal:** raw data to a prediction from the API, with one simple model.
**Build:**
- Git start: the repo has no commit yet and its branch is called `master`. Rename it to `main` (`git branch -M main`), create `.gitignore` first, make a first commit with the planning files, then create `develop`, then `projet-modele`.
- Folders, both requirements files, short `README.md`.
- `data/generate_data.py`: applies D2, prints rows before and after (28,242 then 13,130).
- `training/preparation.py`: D3 to D6, with RandomForest `max_depth=10` as first `CONFIG_CHAMPION`.
- `ci/entrainer_ci.py`: trains it, prints MAE / RMSE / R², writes `api/model/`.
- `api/app.py`: `/health` returns `{"status": "ok"}`; `/predict` takes `area, item, year, rainfall_mm, pesticides_tonnes, avg_temp` and returns `{"yield_t_ha": ...}`. D8, D9.
- `tests/test_api.py`: health, one valid prediction, wrong type, unknown country, unknown crop. Uses FastAPI's `TestClient`, no server needed.

**Done when:**
- [ ] `python data/generate_data.py` prints the row counts and no (area, item, year) appears twice.
- [ ] `python -m ci.entrainer_ci` prints the 3 metrics and creates `api/model/`.
- [ ] `python -m pytest tests -v` is all green.
- [ ] In http://localhost:8000/docs, a valid request gives a yield in t/ha and an unknown country gives 422.
- [ ] `git status` shows no `venv/`, `api/model/` or `mlflow.db`.

### Step 2: Trials and MLflow (Hii, 25-26 Dec), branch `projet-mlflow`
**Goal:** compare real trials, keep the proof, choose the best.
**Build:**
- `training/train_mlflow.py`: the 3 trials of D5, one run each, with parameters, 3 metrics and model. Reads `MLFLOW_TRACKING_URI` (default local).
- `training/lire_runs.py`: table of runs sorted by MAE, prints the best.
- `training/train_autolog.py`: one run with MLflow autolog.
- Update `CONFIG_CHAMPION` with the best trial.
- `notebooks/crop_yield_model.ipynb`: short. Look at the data, first model, predicted vs real plot, and a comparison of random split vs time split (shows why D3 matters). Saved with its outputs.
- `docs/REFLEXION.md` (French): why these metrics, why the time split, which trial won and why, limits of the model.
- **Limit to state honestly** (notebook and REFLEXION): simply repeating the last known yield of the same country and crop gives MAE 1.01, slightly better than our best model (1.19). Rainfall never changes over the years for a country in this file, so the model mostly learns the usual level of each country and crop. The project's focus is the MLOps chain. Do not hide this, and do not add features to beat it without asking.

**Done when:**
- [ ] `python -m training.train_mlflow` then `python -m training.lire_runs` shows 3 trials with different settings and all metrics.
- [ ] MLflow UI shows the runs, each with its model, and the trials can be compared.
- [ ] The notebook runs from top to bottom without error.
- [ ] The best trial in `lire_runs` is the one in `CONFIG_CHAMPION`. Tests still green.

### Step 3: Registry and final API (Hii, 27 Dec), branch `projet-api`, then handoff
**Goal:** the API serves the champion of the registry; the project is ready for the teammate.
**Build:**
- The 7 scripts of `registry/` (table above).
- `tests/test_ci.py`: checks on the trained model: it loads, predicts a positive number, and its test R² is above 0.90 (we measured about 0.93; explain it in a comment).
- README: how to install, train, run and test.
- PROGRESS.md: handoff section filled for the teammate.

**Done when:**
- [ ] `register_model`, `load_champion`, `charger_modele`, `enregistrer_local` and `deplacer_alias` run without error; the UI shows several versions and `@champion`.
- [ ] `exporter_modele`, then the API, answers with the champion.
- [ ] With `$env:MODEL_URI="models:/crop-yield-model@champion"`, the API also works (then `Remove-Item Env:MODEL_URI`).
- [ ] `python -m pytest tests -v` is all green.
- [ ] A fresh `git clone` in another folder works by following only the README.
- [ ] `develop` is pushed and the teammate is a collaborator on the repo.

(`enregistrer_modele.py` needs the MLflow server, so it is tested in Step 4.)

### Step 4: Docker and Compose (teammate, 28-29 Dec), branch `projet-docker`
**Goal:** API and MLflow run in containers with one command.
**Build:**
- `docker/Dockerfile`: `python:3.13-slim`; copy and install `requirements.txt` first (cache), then copy `api/`; run `uvicorn api.app:app --host 0.0.0.0 --port 8000`.
- `.dockerignore` at the repo root: `venv/`, `.git/`, `mlruns/`, `mlflow.db`, `__pycache__/`, `data/`, `notebooks/`. Do **not** exclude `api/model/`.
- `docker/docker-compose.yml`:
  - `mlflow`: image `ghcr.io/mlflow/mlflow:v3.17.1`, port 5000, named volume, `--allowed-hosts mlflow:5000,localhost:5000` (without it the API gets a 403).
  - `api`: `context: ..`, `dockerfile: docker/Dockerfile`, `MLFLOW_TRACKING_URI=http://mlflow:5000`, `MODEL_URI=models:/crop-yield-model@champion`, `depends_on: mlflow`, `restart: on-failure`.
- README: Docker section.

**First start only:** the MLflow server is empty, so the API restarts in a loop until a champion exists. Run `python -m registry.enregistrer_modele` once; the API then starts by itself. The volume keeps the model, so later starts need one command.

**Done when:**
- [ ] `docker build -f docker/Dockerfile -t crop-yield-api:1.0 .` works, and `docker run --rm -p 8000:8000 crop-yield-api:1.0` answers on `/health` and `/predict`.
- [ ] After the first registration: `docker compose -f docker/docker-compose.yml down`, then `... up -d`: both services are up and `/predict` answers.
- [ ] `docker compose -f docker/docker-compose.yml logs api` shows the model loaded from the registry.

### Step 5: GitHub Actions and GHCR (teammate, 30 Dec), branch `projet-cicd`
**Goal:** each push is tested; `develop` publishes the image.
**Build:** `.github/workflows/ci.yml`:
- Runs on push to `develop` and `projet-*`, and on pull requests to `develop`.
- Job `tests`: Python 3.13, install, `python -m ci.entrainer_ci`, `python -m pytest tests -v`, keep `api/model/` as an artifact.
- Job `image` (`needs: tests`): get the artifact back into `api/model/`, build the image. Only on `develop`: log in to GHCR with `GITHUB_TOKEN` (`permissions: packages: write`), push tags `latest` and commit SHA. The image name must be lowercase.

**Done when:**
- [ ] A push on `projet-cicd` is green and does not publish.
- [ ] A test broken on purpose makes the run red and blocks the image; fixed, it is green again.
- [ ] After the merge, `crop-yield-api:latest` is in GitHub Packages, and `docker pull` + `docker run` answers on `/health`.

### Step 6: Jenkins and webhook (teammate, 31 Dec - 1 Jan), branch `projet-jenkins`
**Goal:** the same pipeline in Jenkins, started by a push.
**Build:**
- `jenkins/` (Dockerfile, plugins.txt, docker-compose.yml): Jenkins in Docker, see TP6 sections 11-12.
- `Jenkinsfile`: stages Installer, Entrainer, Tests (junit report), Image Docker, Publier sur GHCR (only on `develop`, tag `jenkins-<build number>`, credentials ID `github-pat`).
- README: CI/CD section.

**By hand (TP6 sections 14-16):** create a GitHub token (`repo`, `write:packages`) and store it only in Jenkins; create a multibranch job with filter `develop projet-*`; run `ngrok http 8080`; add the webhook `https://<ngrok address>/github-webhook/` (final slash required).

**Watch out:**
- On a personal repo, only the **owner** can open Settings > Webhooks. If Jenkins runs on the teammate's PC, they send the ngrok address and the owner adds the webhook.
- The free ngrok address can change at each start: use the free fixed domain of the account.
- Jenkins is visible on the Internet while ngrok runs: strong admin password, stop ngrok after use.
- With the teammate's token, the simplest is to publish under the teammate's account: `ghcr.io/<token owner>/crop-yield-api:jenkins-<n>`.

**Done when:**
- [ ] The webhook shows a 200 response in Recent Deliveries.
- [ ] A push starts a Jenkins build without a click, and all stages are green.
- [ ] On `develop`, the `jenkins-<n>` tag is visible in GitHub Packages.
- [ ] No token appears in the repo or in the logs.

### Step 7: Finish (2-3 Jan)
**A. Required (both), branch `projet-final`**
- README: chain diagram, results table, commands, who did what.
- Slides (PowerPoint or PDF), 5 minutes max, content of R13.
- Demo rehearsed twice with a timer. A CI run can take several minutes: start the push first, keep an already finished run open as a backup.
- Each member explains every part to the other.

**Done when:**
- [ ] Every line R1 to R14 is checked against the repo.
- [ ] The full demo fits in 5 minutes.
- [ ] `git log --all` shows commits from both members, and no secret is in the history.
- [ ] The teacher has access to the private repo.

**B. Bonus Kubernetes (teammate), branch `projet-kubernetes`. Only if Steps 4 to 6 work by 2 Jan; otherwise skip.**
- `k8s/configmap.yaml` (`MODEL_URI=api/model`), `deployment.yaml` (2 replicas, readiness and liveness on `/health`, resources, RollingUpdate with `maxUnavailable: 0`), `service.yaml` (NodePort). Local cluster with Minikube, see TP7.

**Done when:**
- [ ] `kubectl get pods` shows 2/2 ready pods and the API answers through the service.
- [ ] Updating the image 1.0 to 2.0 while sending requests gives only 200 responses, and `kubectl rollout undo` works.
