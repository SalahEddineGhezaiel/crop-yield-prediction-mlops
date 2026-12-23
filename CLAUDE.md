# Crop yield prediction: MLOps project

Academic project in a team of two. Goal: predict crop yield (t/ha), with a full MLOps chain.
Read `docs/PROGRESS.md` first (where we are), then the current step in `docs/DESIGN.md`.

## Commands (PowerShell, always from the repo root)
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
python data/generate_data.py             # raw CSV -> data/crop_yield.csv
python -m ci.entrainer_ci                # trains the chosen model -> api/model/
python -m training.train_mlflow          # tracked trials
mlflow ui --backend-store-uri sqlite:///mlflow.db    # http://localhost:5000
uvicorn api.app:app --port 8000          # http://localhost:8000/docs
python -m pytest tests -v
docker compose -f docker/docker-compose.yml up -d --build
```
Some commands only work once their step is done (see PROGRESS.md).

## Rules
- Do only the current step. Add nothing that is not in DESIGN.md without asking.
- Show a short plan and wait for approval before writing code.
- One branch per part (names in DESIGN.md), created from `develop`, merged with `git merge --no-ff`. Never work directly on `develop`.
- Commit messages start with `Projet : `. Commit, push or merge only when the user says so.
- Each member commits from their own machine and GitHub account. Never change the git identity.
- No token or password in any file, commit, log or screenshot.
- Never in Git: `venv/`, `mlruns/`, `mlflow.db`, `api/model/`, `__pycache__/`.
- Keep the code simple: both students must explain every file at the oral. Comments, README and REFLEXION.md in French.
- When a step is finished: run its "done when" checks, show the real output, then update PROGRESS.md.

## Gotchas
- Use `python -m pytest`, not `pytest`: plain `pytest` cannot import `api`. Same for `python -m training.xxx`.
- `log_model` / `save_model` need `serialization_format="cloudpickle"`: MLflow 3's default format can refuse scikit-learn forests.
- `save_model` refuses a non-empty folder: delete `api/model/` first.
- Python 3.13 everywhere (venv, CI, Docker), with the exact versions in `requirements.txt`.
- Always limit the forest's `max_depth` (20 at most): without a limit the model file is over 100 MB.
- The API loads its model at startup: restart it after changing the model.
- In PowerShell write `curl.exe`, not `curl`.
- YAML files: spaces only, never tabs.
