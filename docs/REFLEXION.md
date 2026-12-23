# Réflexion sur le modèle

But : prédire le rendement d'une culture (en t/ha) pour une année future.

## Pourquoi ces métriques ?

| Métrique | Ce qu'elle dit | Pourquoi on la garde |
|---|---|---|
| **MAE** (principale) | erreur moyenne, en t/ha | facile à expliquer : « on se trompe en moyenne de 1,18 t/ha » |
| RMSE | comme la MAE, mais les grosses erreurs comptent plus | montre s'il y a quelques très mauvaises prédictions |
| R² | part des variations expliquée par le modèle | sans unité, proche de 1 si le modèle est bon |

On choisit l'essai qui a la plus petite MAE sur le test. Si deux essais sont presque égaux, on prend
le plus simple.

## Pourquoi séparer par année ?

- Train : avant 2010 (10 775 lignes). Test : 2010 et après (2 355 lignes).
- L'usage réel est de prédire une année future. Le test doit donc être dans le futur du train.
- Avec une séparation au hasard, le modèle a souvent déjà vu l'année d'avant et l'année d'après pour le
  même pays et la même culture. Le score devient trop beau : MAE 0,69 au hasard contre 1,18 par année,
  avec le même modèle et les mêmes données (voir le notebook).

## Quel essai gagne ?

Scores sur le test, enregistrés dans MLflow (`python -m training.lire_runs`) :

| Essai | MAE | RMSE | R² |
|---|---|---|---|
| **Forêt, `max_depth=20`** | **1,18** | **2,32** | **0,93** |
| Forêt, `max_depth=10` | 1,77 | 2,89 | 0,89 |
| Ridge | 3,19 | 4,75 | 0,70 |

- **Ridge** est linéaire : il additionne un effet « pays » et un effet « culture ». Il ne peut pas
  apprendre qu'un pays est bon pour une culture et mauvais pour une autre.
- **La forêt** peut apprendre ces combinaisons. Avec 20 niveaux au lieu de 10, elle distingue plus de cas.
- L'écart est net sur les trois métriques : on retient `max_depth=20` (`CONFIG_CHAMPION`).
- Le prix à payer : un modèle d'environ 60 Mo. On ne va pas plus loin, car sans limite de profondeur le
  fichier dépasse 100 Mo.

Autolog (`training/train_autolog.py`) enregistre tout sans effort, mais ses métriques sont mesurées sur
le **train** : pour Ridge, MAE 2,73 au lieu de 3,19 sur le test. On ne s'en sert donc pas pour choisir.

## Limites du modèle

1. **Une règle très simple fait un peu mieux.** Répéter le dernier rendement connu avant 2010 pour le même
   pays et la même culture donne une MAE de **1,01**, contre **1,18** pour notre modèle. (Pour 26 lignes sans
   rendement connu avant 2010, la règle prend la moyenne du train.)
2. **La pluie n'apporte pas d'information sur l'année.** Dans ce fichier, elle ne change jamais pour un même
   pays. Le modèle apprend surtout le niveau habituel de chaque pays et de chaque culture.
3. **Une forêt ne prolonge pas une tendance.** Pour une année après 2009, elle réutilise ce qu'elle a appris
   sur les dernières années du train.
4. **L'erreur dépend de la culture** : environ 0,3 t/ha pour le soja, mais 2,3 t/ha pour la pomme de terre,
   dont le rendement est beaucoup plus élevé.
5. **Le test a servi à choisir l'essai.** Le score du gagnant peut donc être un peu optimiste. Avec
   seulement trois essais et des écarts nets, l'effet est sans doute faible.

Le projet porte d'abord sur la chaîne MLOps : données, suivi des essais, registre, API, conteneurs et CI/CD.
Pour améliorer le modèle, la première idée serait de lui donner le dernier rendement connu.
