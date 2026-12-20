# Deux interfaces locales : choisir celle à présenter

**Option Streamlit (technologie citée dans la fiche EMSI)**
1. Extraire le ZIP ; fermer les anciennes fenêtres CMD.
2. Double-cliquer sur `LANCER_STREAMLIT_WINDOWS.bat`.
3. Laisser installer les bibliothèques la première fois (Internet requis).
4. Ouvrir http://127.0.0.1:8501 . Ne pas fermer CMD.

**Option HTML/CSS/JS + FastAPI**
1. Double-cliquer sur `LANCER_WINDOWS.bat`.
2. Ouvrir http://127.0.0.1:7860 .

**Expérience DistilBERT (GPU recommandé)**
Ouvrir `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` dans Google Colab, activer un runtime GPU, téléverser le ZIP du projet et exécuter les cellules dans l'ordre. Le notebook entraîne sur les e-mails avec séparation 70/15/15 et exporte le modèle ainsi que les métriques. Le script `ENTRAINER_DISTILBERT_WINDOWS.bat` reste possible en local, mais le CPU du PC étudiant peut être lent. Tant que le notebook n'a pas été exécuté, aucun score DistilBERT n'est revendiqué.

**Validation Streamlit**
Après lancement de `LANCER_STREAMLIT_WINDOWS.bat`, confirmer que la page s'affiche sur `http://127.0.0.1:8501`, puis tester un `.eml` légitime et un `.eml` de phishing d'exemple. Garder la fenêtre CMD ouverte.

**Audit manuel**
Consulter le pré-audit dans `data/audit_manuel_echantillon.csv` et valider humainement les cas signalés dans `docs/RESULTATS_PREAUDIT_IA.md`. Les URL sont neutralisées et ne doivent jamais être ouvertes.

Aucune URL soumise n’est ouverte. `bundle.joblib` réel est inclus dans l’archive ; aucun transfert depuis V4 n’est requis.

---

# Installation Windows - PhishFusion AI - Remise complète EMSI

1. Téléchargez et décompressez le ZIP `PhishFusion_AI_EMSI_COMPLET_REEL.zip` dans Téléchargements.
2. Ouvrez le dossier `PhishFusion_AI_EMSI_COMPLET_REEL` qui contient `LANCER_WINDOWS.bat`.
3. Fermez les anciennes versions avec `Ctrl + C` dans leurs consoles CMD : le port 7860 doit être libre.
4. Double-cliquez sur `LANCER_WINDOWS.bat`. La première installation des bibliothèques nécessite Internet.
5. La console vérifie le SHA256 du bundle entraîné et des CSV ; elle doit afficher « MODELE REEL PRESENT ».
6. Lorsque `Uvicorn running on http://127.0.0.1:7860` apparaît, ouvrez ce lien dans Chrome.
7. Gardez la fenêtre CMD ouverte pendant l’utilisation. Le logo phishing, l’interface HTML/CSS, les modèles et les jeux de données sont déjà dans le dossier. **Il n’est pas nécessaire de copier V4 ou de cliquer sur le script d’importation.**
8. Pour les tests automatisés : `TESTER_WINDOWS.bat` ; pour refaire l’évaluation URL par groupes de domaines : `VALIDER_DOMAINES_WINDOWS.bat` ; pour ISCX numérique : onglet Benchmark ISCX.

**Préparer la soutenance (7 minutes)** : montrer un email légitime, un phishing fictif, le rapport PDF, la comparaison des modèles, le benchmark ISCX et la validation indépendante sur les URL brutes Kaggle.

**Précautions** : le modèle joblib est un artefact exécutable via désérialisation Python ; ne le remplacez pas par des fichiers tiers non vérifiés. Le code ne visite pas les URL soumises. Les valeurs affichées sont des scores indicatifs non calibrés.
