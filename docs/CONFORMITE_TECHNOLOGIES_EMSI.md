# Conformité technique, sans présenter des preuves fictives

| Élément de la fiche EMSI | Fichier / implémentation | État |
|---|---|---|
| TF-IDF + régression logistique | `train.py`, `models/bundle.joblib`, `models/metrics.json` | entraîné et testé |
| DistilBERT **ou** embeddings + classificateur | LSA + LR dans le bundle | **alternative NLP déjà implémentée et mesurée** |
| DistilBERT (expérience complémentaire) | `scripts/train_distilbert.py`, `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` | pipeline 70/15/15 prêt; entraînement réel à lancer sur Colab GPU; aucune métrique inventée |
| XGBoost URLs brutes | `src/analysis.py`, bundle réel | entraîné; FPR à discuter |
| ISCX-URL2016 | `data/raw/iscx2016`, benchmark 79 features | entraîné distinct des URL en direct |
| BeautifulSoup | `src/analysis.py` | en fonctionnement |
| tldextract | `src/quality.py`, `requirements_streamlit.txt` | utilisé si installé, offline ; fallback heuristique |
| FastAPI | `server.py` | testé |
| Streamlit | `streamlit_app.py`, `LANCER_STREAMLIT_WINDOWS.bat` | code et syntaxe vérifiés; exécution réelle sur PC Windows à confirmer |
| HTML/CSS/JS | `web/`, `server.py` | interface historique testée |
| Macro-F1, Recall, FPR, PR-AUC et ablation | `models/metrics.json`, `docs/` | résultats existants documentés |

La fiche présente les technologies comme choix d’implémentation et dit **« DistilBERT ou embeddings + classificateur »**. Les deux interfaces sont livrées pour répondre à la demande sans retirer la version HTML/CSS appréciée par les étudiants.


## Mise à jour du 17 décembre 2026

- DistilBERT est intégré comme score complémentaire optionnel en inférence locale; le score de fusion conserve LSA/LR jusqu'à validation des métriques DistilBERT.
- La validation croisée de fusion est reproductible avec `python scripts/evaluate_fusion_cv.py`. Elle rapporte Macro-F1/Accuracy/Recall/FPR et PR-AUC, en signalant les limites des 128 couples.
- L'audit des licences est dans `docs/AUDIT_PROVENANCE_LICENCES.md`; la page Kaggle originale doit être vérifiée avant redistribution publique et la licence ISCX doit être confirmée auprès du fournisseur.
- Un pré-audit IA des 80 exemples est livré (`data/audit_manuel_echantillon.csv`); la validation humaine des 14 cas incertains et 5 désaccords reste à effectuer.
