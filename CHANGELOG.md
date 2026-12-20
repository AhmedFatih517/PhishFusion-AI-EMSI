# Changelog — Remise complète 17 novembre 2026

- `bundle.joblib` réel transmis et inclus directement : plus de dépendance à une copie V4/V5.
- `metrics.json`, `provenance.json`, `emails_reels.csv`, `urls_reelles.csv` et `paired_reels.csv` inclus, checksums vérifiés.
- Affichage du logo phishing transmis dans l’interface HTML/CSS statique.
- Évaluation indépendante par groupes de domaines sur URLs brutes Kaggle : zéro groupe commun, 9 933 URL test, Accuracy 78,39 %, FPR 26,18 %.
- Rapport final de 12 pages actualisé, PowerPoint de 11 diapositives actualisé.
- Benchmark ISCX 79 caractéristiques, distinct du modèle URL en direct.
- Correction du lanceur Windows et guides de reproduction.


# Mise à jour — Préparation des derniers livrables (17 décembre 2026)

- Ajout d'un notebook Google Colab pour entraîner DistilBERT avec split 70/15/15, validation de l'époque et test final séparé.
- Amélioration du script DistilBERT : masquage des identifiants/adresses en mémoire, historique, prédictions de test sans texte brut et métriques complètes.
- Ajout d'un score DistilBERT complémentaire en inférence locale si les poids fine-tunés sont présents; LSA/LR reste le moteur fusionné jusqu'à comparaison validée.
- Ajout d'une validation croisée répétée de la fusion et de son rapport de limites.
- Ajout d'un échantillon redigé de 80 éléments pour revue humaine et d'un audit documentaire des licences/provenances.
- Exécution locale des tests et démarrage Streamlit sur Windows à reconfirmer après intégration des poids DistilBERT.
