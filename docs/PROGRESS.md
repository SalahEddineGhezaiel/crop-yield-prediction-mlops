# PROGRESS

Update this file at the end of each step. Keep it short.

## Status
| Step | Who | Status |
|---|---|---|
| 1. Simple version end to end | Hii | Done |
| 2. Trials and MLflow | Hii | To do |
| 3. Registry and final API | Hii | To do |
| 4. Docker and Compose | Teammate | To do |
| 5. GitHub Actions and GHCR | Teammate | To do |
| 6. Jenkins and webhook | Teammate | To do |
| 7A. README, slides, demo | Both | To do |
| 7B. Kubernetes (bonus) | Teammate | Only if 4 to 6 work by 2 Jan |

## Done
- Planning: CLAUDE.md, DESIGN.md, PROGRESS.md.
- Dataset downloaded in `data/raw/` and checked (facts in DESIGN.md, D1 to D5).
- Step 1 (branch `projet-modele`): cleaning, training, API and 6 tests. The five "done when" checks pass.

## Next step
**Step 2** (branch `projet-mlflow`, created from `develop`).

## Results to remember
- Rows: 28,242 before cleaning, 13,130 after. Train 10,775, test 2,355.

| Trial (test set) | MAE | RMSE | R² |
|---|---|---|---|
| RandomForest `max_depth=10` (current `CONFIG_CHAMPION`) | 1.77 | 2.89 | 0.89 |

## Known issues / open points
- Our best model is slightly behind a very simple rule (repeat the last known yield). Explained in DESIGN.md, Step 2: say it honestly at the oral.
- `/predict` answers 500 instead of 422 if a number is `Infinity`. `Infinity` is not valid JSON, so we accept this limit.

## Handoff to the teammate (fill at the end of Step 3)
- What works, and how to check it in 5 minutes:
- What to install: Git, Python 3.13, Docker Desktop (Step 4), ngrok account (Step 6)
- First thing to do: clone, follow the README, get the tests green, then start Step 4
- Commit from your own GitHub account (`git config user.name` and `user.email`)
