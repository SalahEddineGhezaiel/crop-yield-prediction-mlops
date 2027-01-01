# PROGRESS

Update this file at the end of each step. Keep it short.

## Status

| Step                         | Who      | Status |
| ---------------------------- | -------- | ------ |
| 1. Simple version end to end | Hii      | Done   |
| 2. Trials and MLflow         | Hii      | Done   |
| 3. Registry and final API    | Hii      | Done   |
| 4. Docker and Compose        | Teammate | Done   |
| 5. GitHub Actions and GHCR   | Teammate | Done   |
| 6. Jenkins and webhook       | Teammate | Done   |
| 7A. README, slides, demo     | Both     | README and slides done, demo left |
| 7B. Kubernetes (bonus)       | Teammate | Done   |

## Done

- Planning: CLAUDE.md, DESIGN.md, PROGRESS.md.
- Dataset downloaded in `data/raw/` and checked (facts in DESIGN.md, D1 to D5).
- Step 1 (branch `projet-modele`): cleaning, training, API and 6 tests. The five "done when" checks pass.
- Step 2 (branch `projet-mlflow`): 3 MLflow trials plus one autolog run, notebook, `docs/REFLEXION.md`. `CONFIG_CHAMPION` is now `max_depth=20`. The four "done when" checks pass.
- Step 3 (branch `projet-api`): the 7 `registry/` scripts, `tests/test_ci.py`, README. Checked: registry with 3 versions and `@champion`, rollback demo, API with both `MODEL_URI` values, 8 tests, and a fresh clone that works with only the README.
- Step 4 (branch projet-docker): Dockerfile, .dockerignore, Compose (API + MLflow), README. The three "done when" checks pass.
- Step 5 (branch `projet-cicd`): `.github/workflows/ci.yml`. Tests then image build on each push; the image is published to GHCR from `develop`.
- Step 6 (branch `projet-jenkins`): `Jenkinsfile` and `jenkins/`, multibranch job, webhook through ngrok. A push starts a green build on `projet-jenkins`. On `develop`, the `jenkins-<n>` image is published: the teammate confirmed it in his GitHub Packages.
- Step 7B (branch `projet-kubernetes`): `k8s/` (ConfigMap, Deployment, Service), namespace `crop-yield`, README. Checked: 2/2 pods, `/health` and `/predict` through the Service; update 1.0 to 2.0 with 447 requests, all 200; `rollout undo` back to 1.0.
- Step 7A (branch `projet-final`): README (chain diagram, results, repo structure, who did what), R1 to R14 and B1 checked, whole Git history searched for secrets. Slides done, kept out of the repo.

## Next step

**Step 7A**, by hand: rehearse the demo twice with a timer (5 minutes max), and give the teacher access to the private repo.

## Results to remember

- Rows: 28,242 before cleaning, 13,130 after. Train 10,775, test 2,355.

| Trial (test set)                                        | MAE  | RMSE | R²   |
| ------------------------------------------------------- | ---- | ---- | ---- |
| RandomForest `max_depth=20` (current `CONFIG_CHAMPION`) | 1.18 | 2.32 | 0.93 |
| RandomForest `max_depth=10`                             | 1.77 | 2.89 | 0.89 |
| Ridge                                                   | 3.19 | 4.75 | 0.70 |

- Rollback demo (`deplacer_alias`), Tunisia, Sorghum, 2013, real yield 0.51 t/ha: champion (depth 20) 0.47, other version (depth 10) 1.29, champion again 0.47.
- Same forest and same data with a random split: MAE 0.69. Simple rule (last known yield): MAE 1.01.

## Known issues / open points

- The MLflow runs are local (`mlflow.db`, `mlruns/`, not in Git). On another machine: `python -m training.train_mlflow`.
- Each run of `deplacer_alias` or `enregistrer_local` adds a version to the registry (about 60 MB on disk for `enregistrer_local`). This is normal.
- To run the notebook: `pip install jupyter`, then `python -m nbconvert --to notebook --execute --inplace notebooks/crop_yield_model.ipynb`.
- Our best model is slightly behind a very simple rule (repeat the last known yield). Explained in DESIGN.md, Step 2: say it honestly at the oral.
- `/predict` answers 500 instead of 422 if a number is `Infinity`. `Infinity` is not valid JSON, so we accept this limit.
- The GHCR image is under the owner's account. If `docker pull` is denied for the teammate, the owner gives access in the package settings.
- Jenkins and ngrok run on the teammate's PC: the webhook only works while both are running.
- The Jenkins image is published under `abderrahmen-attia` (private package). The GitHub Actions image stays under the owner's account.
- Kubernetes runs on a local one-node Minikube; images are loaded by hand and deployment is not part of CI/CD. Image 2.0 is the same image as 1.0 with another tag.

## Handoff to the teammate

- What works: data, training, 3 tracked trials, registry with `@champion`, API, 8 tests.
- How to check it in 5 minutes, after the README install: `python -m ci.entrainer_ci` (MAE 1.18, R² 0.93), `python -m pytest tests -v` (8 passed), `uvicorn api.app:app --port 8000`, then try `/predict` in http://localhost:8000/docs.
- The registry is local to each machine. To rebuild it: README, "Comparer les essais" then "Utiliser le registre".
- For Step 4: `api/model/` must exist before `docker build`. `enregistrer_modele` was tried once on a temporary local MLflow server, not yet in Compose. At startup the API prints `Modèle chargé : <MODEL_URI>`: look for it in the Docker logs.
- What to install: Git, Python 3.13, Docker Desktop (Step 4), ngrok account (Step 6)
- What to read: the TP5, TP6 and TP7 PDFs (Hii sends them). Keep them out of Git.
- First thing to do: clone, follow the README, get the tests green, then start Step 4
- Commit from your own GitHub account (`git config user.name` and `user.email`)
