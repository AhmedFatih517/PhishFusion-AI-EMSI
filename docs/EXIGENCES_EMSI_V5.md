# Matrice de conformité — Projet 03 PhishFusion AI

**Exigences de la fiche EMSI pages 5–6.**

| Exigence | Preuve disponible | État |
|---|---|---|
| Email texte ou fichier .eml | `src/analysis.py`, `web/index.html`, `streamlit_app.py`, `tests/test_html_api.py` | Implémenté et testé |
| URL supplémentaire ou URL seule | `server.py`, `streamlit_app.py`, `url_matrix`, test URL seule | Implémenté et testé |
| Extraction passive des URL | `extract_urls`, `parse_eml` | Implémenté et testé |
| Baseline TF-IDF + LR | `train.py`, `models/metrics_V4_observed.json` | Code et métriques |
| Embeddings + classificateur | LSA/TruncatedSVD + LR (alternative autorisée) | Code et métriques |
| Modèle URL XGBoost | `train.py`, `src/analysis.py` | Code et métriques ; FPR élevé |
| Fusion et ablation | `score_message`, `metrics.json`, `fusion_cv_metrics.json` | Fonctionnelle; CV répétée documentée; pas de gain Macro-F1 au seuil 0,5, PR-AUC moyenne meilleure |
| Explication, conseils | Signaux, adresses défanguées, recommandations | Implémenté et testé |
| Rapport PDF individuel | `src/reporting.py`, `/webapi/report` | Implémenté et testé |
| Interface utilisateur | `web/`, `streamlit_app.py` | HTML/CSS/JS testé; Streamlit livré, lancement réel sur Windows à confirmer |
| FastAPI | `server.py`, `/docs` | Implémenté et testé |
| Macro-F1, recall, FPR, PR-AUC | `metrics.json` et figures rapport | Calculs présents |
| Corpus e-mail explicite | Nazario_5 Zenodo | Source et licence documentées; pré-audit IA de 80 exemples livré; validation humaine à signer |
| Corpus ISCX-URL2016 original | `PREPARER_ISCX2016_WINDOWS.bat` | **CSV numériques fournis et évalués ; URL brutes non comprises** |
| Cohérence des labels | Mapping contrôlé, exclusion spam/malware/defacement | **Audit de cohérence source réalisé ; aucune URL brute pour revalidation sémantique** |
| Indépendance externe / campagne | Split aléatoire email et groupes de domaines URL | **Group split URL V4 déclaré ; revalidation proposée / pas de domaine dans ISCX** |
| Code, README, tests, demo 7 min | Archive, 42 tests, guide, rapport et slides | Prêts |

**Note :** les tests automatisés valident le fonctionnement logiciel, non la qualité des annotations ni la validité externe des performances de détection.


### Benchmark supplémentaire ISCX (fichiers transmis novembre 2026)

All.csv (79 variables + classe), Phishing.csv (benign et phishing) et All_BestFirst.csv (8 variables sélectionnées) ont été inspectés. Une étude séparée XGBoost / régression logistique a été exécutée après déduplication. Les résultats se trouvent dans `models/iscx_feature_benchmark/` et sont visibles dans l'onglet `Benchmark ISCX`. Cette étude **ne remplace pas** l'inférence sur URL brute ; la capture CIC/UNB et les hashes sont fournis, la revue manuelle et le split par domaine/campagne restent impossibles ou incomplets.

## Technologies alignées sur la fiche (ajout de conformité)

- **Streamlit** : `streamlit_app.py`, `LANCER_STREAMLIT_WINDOWS.bat`, `requirements_streamlit.txt`. Deuxième interface (HTML/CSS + FastAPI conservée).
- **Transformers/DistilBERT** : `scripts/train_distilbert.py`, `ENTRAINER_DISTILBERT_WINDOWS.bat` pour une expérience complémentaire. Poids et métriques DistilBERT **non entraînés dans cette livraison** ; l’alternative « embeddings + classificateur » est déjà réalisée et mesurée (LSA/LR).
- **tldextract** : `src/quality.py` utilise les suffixes publics embarqués hors-ligne si le module est installé. L’évaluation antérieure conservée reste celle observée sur l’environnement source.


## Compléments du 17 décembre 2026

- Notebook Colab de fine-tuning DistilBERT livré; le résultat réel dépend encore de son exécution GPU.
- Le score DistilBERT est affiché comme comparaison complémentaire si le dossier de poids local existe; il ne modifie pas la fusion principale avant validation.
- Audit de provenance/licences ajouté dans `docs/AUDIT_PROVENANCE_LICENCES.md`.
- Pré-audit IA livré dans `data/audit_manuel_echantillon.csv`; validation humaine des cas incertains/désaccords requise. Les URL restent neutralisées et ne doivent jamais être ouvertes.
