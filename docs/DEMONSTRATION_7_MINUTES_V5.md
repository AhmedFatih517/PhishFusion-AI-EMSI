# Présentation orale (7 minutes) — PhishFusion AI

**Ahmed FATIH et Yahya NORRI**, encadrés par **Moumen Idrissi**, EMSI / 5CIRA-G1.

- 0:00–0:45 : problème du phishing et objectif de fusion texte/URL.
- 0:45–1:30 : architecture Streamlit (ou HTML/CSS/JS) + FastAPI + ML.
- 1:30–2:35 : e-mail légitime fictif, parsing et justification.
- 2:35–4:00 : e-mail phishing fictif avec URL, verdict, scores et signaux.
- 4:00–5:00 : PDF d'analyse et CSV en lot.
- 5:00–6:15 : baseline TF-IDF, embeddings LSA, URL XGBoost, métriques et ablation.
- 6:15–7:00 : limites : CSV ISCX numériques obtenus via CIC et évalués séparément, revue des labels et test par campagne à consolider.

**Ne pas affirmer de gain de Macro-F1 de fusion** : les résultats V4 ne montrent pas cette amélioration sur les 128 paires.

### Démarrer la version conforme

- `LANCER_STREAMLIT_WINDOWS.bat` : interface Streamlit, http://127.0.0.1:8501.
- `LANCER_WINDOWS.bat` : interface HTML/CSS/JS, http://127.0.0.1:7860.
- La fiche autorise **DistilBERT ou embeddings + classificateur** ; expliquer que l'option mesurée est LSA + LR. Ne pas présenter l'option DistilBERT comme entraînée.
