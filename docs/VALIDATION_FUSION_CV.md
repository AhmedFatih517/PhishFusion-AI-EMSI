# Validation croisée de la fusion — PhishFusion AI

## Protocole

- Fichier : `data/paired_reels.csv`.
- Taille : 128 couples (100 légitimes, 28 phishing).
- Modèles : LSA/LR pour le texte et XGBoost pour l'URL.
- Comparaison : texte seul, URL seule et fusion pondérée fixe (65 % texte + 35 % score URL maximal).
- Validation : RepeatedStratifiedKFold, 4 plis × 10 répétitions, seuil de décision 0,5.
- Aucun réglage de poids sur les plis de test.

## Résultats

Les valeurs détaillées (moyenne et écart-type sur les 40 plis) sont dans `models/fusion_cv_metrics.json`; les mesures de chaque pli sont dans `models/fusion_cv_folds.csv`.

| Méthode | Accuracy | Macro-F1 | Recall phishing | FPR | PR-AUC |
|---|---:|---:|---:|---:|---:|
| Texte seul | 99,22 % ± 1,37 | 98,79 % ± 2,12 | 96,43 % ± 6,27 | 0,00 % ± 0,00 | 99,29 % ± 1,49 |
| URL seule | 36,72 % ± 5,69 | 36,36 % ± 5,93 | 89,28 % ± 11,09 | 78,00 % ± 7,58 | 60,78 % ± 15,57 |
| Fusion | 99,22 % ± 1,37 | 98,79 % ± 2,12 | 96,43 % ± 6,27 | 0,00 % ± 0,00 | 99,87 % ± 0,48 |

La fusion conserve les mêmes résultats moyens de Macro-F1, Accuracy, Recall et FPR que le texte seul à ce seuil, mais améliore la PR-AUC moyenne (99,87 % contre 99,29 %). Le modèle URL seul est nettement moins fiable sur cette cohorte, notamment en raison de nombreux faux positifs.

## Limites à présenter

- La cohorte appariée ne contient que 128 lignes et seulement 28 exemples phishing.
- Le label de chaque couple provient du message e-mail; il ne constitue pas une annotation indépendante de l'URL.
- 33 groupes de domaines des URL appariées recouvrent le corpus URL d'entraînement selon l'audit antérieur.
- La validation croisée ne remplace pas un test externe par campagne, période et domaine.

**Conclusion scientifique :** la fusion est implémentée et son évaluation est documentée. Sur cette petite cohorte, elle apporte un signal de classement supplémentaire (PR-AUC), mais ne démontre pas de gain de Macro-F1 au seuil 0,5. Ne pas annoncer une amélioration générale de la détection.
