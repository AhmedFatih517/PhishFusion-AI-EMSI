# État des éléments et actions restantes

Tous les fichiers de base nécessaires à la version de préparation sont présents dans cette archive : `bundle.joblib`, métriques, corpus e-mail/URL, corpus apparié, CSV ISCX numériques, provenance et logo. Aucun dataset supplémentaire n'est requis pour lancer l'expérience DistilBERT.

## Actions externes nécessaires avant une remise finale certifiée

1. **DistilBERT :** exécuter `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` dans Google Colab avec GPU, puis réintégrer l'archive de résultats contenant `models/distilbert_model/` et `models/distilbert_metrics.json`.
2. **Streamlit :** lancer `LANCER_STREAMLIT_WINDOWS.bat` sur le PC Windows; confirmer l'affichage et tester une analyse `.eml` ainsi qu'une URL.
3. **Revue humaine :** le pré-audit IA des 80 exemples est rempli. Il reste à valider les 14 cas incertains et les 5 désaccords, puis à signer la revue; voir `docs/RESULTATS_PREAUDIT_IA.md`.
4. **Licences :** vérifier le champ License directement sur Kaggle avant redistribution publique; demander confirmation au fournisseur pour les conditions de redistribution des fichiers ISCX si nécessaire.

Ne pas présenter comme exécuté un entraînement DistilBERT ou un test Streamlit Windows sans preuve. Le pré-audit IA est livré, mais ne doit pas être présenté comme une revue humaine signée.
