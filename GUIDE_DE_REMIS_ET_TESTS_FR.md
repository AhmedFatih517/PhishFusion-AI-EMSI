# Déposer et démontrer PhishFusion AI

Le dossier fourni contient le modèle réellement entraîné, les données, le benchmark ISCX et les rapports. Aucune installation précédente n’est requise.

1. Extraire le ZIP.
2. Arrêter les anciennes instances du programme en appuyant sur `Ctrl+C` dans CMD.
3. Lancer `LANCER_WINDOWS.bat`.
4. Vérifier dans CMD « MODELE REEL PRESENT » ; accéder à http://127.0.0.1:7860.
5. Démonstration : un e-mail bénin, un phishing fictif, une URL, un .eml, une analyse CSV, un PDF exporté, comparaison des modèles et benchmark ISCX numérique.
6. Tester avec `TESTER_WINDOWS.bat`. Les jeux de données et résultats vérifiables sont dans `data/`, `models/` et `docs/`.

Évaluation par groupes de domaines sur URLs brutes Kaggle : `docs/EVALUATION_DOMAINES_URL_REELLES.json`. Ce n’est pas une expérience par domaine sur ISCX, lequel n’inclut pas les domaines.
