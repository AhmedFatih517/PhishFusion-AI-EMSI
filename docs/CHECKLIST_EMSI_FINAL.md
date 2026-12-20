# Checklist du cahier des charges EMSI — Projet 03

| Exigence | Statut | Preuve |
|---|---|---|
| Lire texte + URL ou fichier `.eml` | Fonctionnelle | `server.py`, `src/analysis.py`, tests |
| Extraction URL sans visite | Fonctionnelle | `src/analysis.py`, tests de parsing |
| Classifier texte baseline TF-IDF / LR | Implémenté et évalué V4 | `models/metrics_V4_observed.json` |
| NLP amélioré (embeddings + classificateur) | Implémenté et évalué V4 | LSA/LR + métriques, alternative permise |
| Classifieur URL XGBoost sur URL brutes | Implémenté et évalué V4 | FPR 25,66 % sur corpus Kaggle distinct |
| Fusion texte + URL, explication | Fonctionnelle et évaluée par CV répétée | `models/fusion_cv_metrics.json` : pas de gain Macro-F1 au seuil 0,5, mais PR-AUC moyenne supérieure; limites de la cohorte documentées |
| PDF, CSV, interface, API | HTML/CSS/JS + FastAPI testés; Streamlit livré, exécution Windows encore à confirmer | `streamlit_app.py`, `LANCER_STREAMLIT_WINDOWS.bat` |
| Benchmark ISCX-URL2016 | Réalisé sur variables numériques | `All.csv`, XGBoost JSON, 2 965 lignes test |
| Sources et licences | Audit documentaire ajouté; confirmation Kaggle directe et conditions ISCX à vérifier avant redistribution | `docs/AUDIT_PROVENANCE_LICENCES.md` |
| Cohérence des labels ISCX | **Vérifiée automatiquement** : 15 367 lignes binaires, 544 doublons, 0 conflit | `docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json` ; vérité sémantique non vérifiable sans URL brutes |
| Validation temporelle/domaines | Split de domaine du modèle URL V4 déclaré, non recalculé ici ; **impossible sur les CSV ISCX** | `VALIDER_DOMAINES_WINDOWS.bat` pour le corpus URL brut V4 |
| Code, tests, rapport 8–12 p., démo 7 min | Livrés | Dossier source + tests, rapport 12 pages, PPT 11 slides |

**Attention :** les scores de benchmark numérique ISCX ne sont pas ceux de l’URL saisie dans l’application. Le bundle direct réel doit être récupéré depuis le PC utilisateur pour l’analyse des URL et e-mails sur corpus publics.

## Mise à jour de préparation (17 décembre 2026)

- `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` : notebook Colab prêt; entraînement réel non encore exécuté, donc aucune métrique DistilBERT n'est déclarée.
- `scripts/train_distilbert.py` : split stratifié 70/15/15, sélection de l'époque sur validation, test final séparé, masquage des identifiants/adresses e-mail en mémoire.
- `src/analysis.py` : score DistilBERT complémentaire chargé localement si les poids existent; LSA/LR reste la base du score fusionné jusqu'à comparaison vérifiée.
- `scripts/evaluate_fusion_cv.py` : validation croisée répétée 4 plis × 10; résultats dans `models/fusion_cv_metrics.json`.
- `data/audit_manuel_echantillon.csv` : 80 exemples pré-annotés par IA; 14 incertains et 5 désaccords à valider humainement et à signer. Détails : `docs/RESULTATS_PREAUDIT_IA.md`.
- Tests automatisés de la préparation : exécution à confirmer dans le rapport final après modification.
- Streamlit : syntaxe Python vérifiée; démarrage réel à confirmer sur le PC Windows de l'étudiant.

## Ajouts de conformité (17 novembre 2026)

- `streamlit_app.py` : deuxième interface complète, styles CSS sobres, analyse texte/URL/.eml/CSV, scores, benchmark ISCX, export PDF. Exécution Windows : `LANCER_STREAMLIT_WINDOWS.bat`.
- `requirements_streamlit.txt` : Streamlit et tldextract ; regroupement de domaines utilise le snapshot de suffixes embarqué si disponible.
- `scripts/train_distilbert.py` et le notebook Colab : entraînement DistilBERT prêt à exécuter; tant que Colab n'a pas produit `distilbert_metrics.json` et les poids, DistilBERT reste non entraîné dans la remise.
- L'interface HTML/CSS/JS + FastAPI précédemment testée reste disponible avec `LANCER_WINDOWS.bat`.
- Limitations documentées sans correction fictive de données ou de métriques.
