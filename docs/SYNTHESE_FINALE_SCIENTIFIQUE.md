# PhishFusion AI — synthèse de validation (17 novembre 2026)

**Étudiants :** Ahmed FATIH, Yahya NORRI  
**Encadrant :** Moumen Idrissi · EMSI 5CIRA-G1

## Modèles embarqués
Le fichier `models/bundle.joblib` fourni par les étudiants est inclus directement dans ce dossier, avec `models/metrics.json` et `data/provenance.json`. Leurs SHA256 et les CSV `emails_reels.csv` et `urls_reelles.csv` sont contrôlés avant démarrage. Les données ont été étiquetées par leurs sources publiques, pas réannotées intégralement.

## Évaluation URL par groupes de domaines (corpus brut V4/Kaggle)
- 26 065 URL dans l'entraînement ; 9 933 dans le test.
- Aucun groupe de domaine approximatif commun entre entraînement et test.
- Accuracy 78,39 %, Macro-F1 78,33 %, Recall phishing 82,92 %, FPR 26,18 %.
- Source vérifiable : `docs/EVALUATION_DOMAINES_URL_REELLES.json`.
- Ceci est une évaluation **distincte** du benchmark ISCX numérique (79 features).

## Audit ISCX-URL2016 (caractéristiques numériques)
- Source documentée par le portail CIC/UNB et capture fournie par les étudiants.
- L'audit de cohérence signale 544 vecteurs numériques doublons et aucune contradiction de label exacte.
- XGBoost 79 features : Accuracy 98,58 % sur test aléatoire après déduplication ; impossible de réaliser un split par domaine sur ces CSV anonymisés.

## Fusion e-mail + URL
Sur les 128 couples déclarés, la fusion donne la même Accuracy et Macro-F1 que le texte seul ; l'amélioration n'est donc pas démontrée sur ces critères.

## Reproductibilité
Lancez `LANCER_WINDOWS.bat` sous Windows, `TESTER_WINDOWS.bat` pour les tests, `VALIDER_DOMAINES_WINDOWS.bat` pour réentraîner un classifieur URL avec groupes disjoints. Les URLs ne sont jamais visitées par le moteur.

**Limites :** source publique ne signifie pas label parfait ; méthode de groupes de domaines approximative, pas validation temporelle ; scores non calibrés, pas garantie de sûreté.


## Addendum du 17 décembre 2026

Une validation croisée répétée (4 plis × 10) a été ajoutée pour la fusion sur les 128 couples : la PR-AUC moyenne passe de 99,29 % (texte seul) à 99,87 % (fusion), tandis que Macro-F1, Accuracy, Recall et FPR restent identiques au seuil 0,5. Cette amélioration de classement ne doit pas être présentée comme une hausse de Macro-F1. Les limites liées à la taille, aux labels hérités des e-mails et au recouvrement de domaines sont détaillées dans `VALIDATION_FUSION_CV.md`.

Le pipeline DistilBERT a été renforcé et un notebook Colab GPU est livré; aucun score ni poids DistilBERT n'est annoncé avant exécution. Un échantillon redigé de revue humaine et un audit documentaire des licences sont également livrés, mais la revue humaine et deux confirmations de licence restent à compléter.
