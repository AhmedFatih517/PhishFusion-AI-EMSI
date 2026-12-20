# PhishFusion AI — Projet 03 EMSI (version avec Streamlit)

**Étudiants :** Ahmed FATIH, Yahya NORRI  
**Encadrant :** Moumen Idrissi  
**Classe :** 5CIRA-G1 — Intelligence artificielle pour la cybersécurité.

## Démarrage Windows

1. Extraire intégralement le ZIP.
2. Exécuter `LANCER_STREAMLIT_WINDOWS.bat` pour l'interface **Streamlit** prévue dans la liste de technologies (navigateur `http://127.0.0.1:8501`). La première exécution installe des dépendances avec Internet.
3. Alternative : `LANCER_WINDOWS.bat` conserve le frontend **HTML/CSS/JS + FastAPI** (`http://127.0.0.1:7860`).
4. Ne pas lancer simultanément deux instances sur le même port. Le modèle réel `models/bundle.joblib` est déjà dans le dossier, aucune importation V4 n'est requise.
5. Choisir l'onglet Analyse, importer `examples/exemple_phishing.eml` puis un `.eml` légitime, montrer scores et export PDF. Tester ensuite `Benchmark ISCX` sur le CSV d'exemple.

## Conformité au cahier des charges (pages 5–6)

- Entrée : texte + URL ou `.eml`, CSV. Extraction URL passive ; aucun lien suspect n'est ouvert.
- Texte baseline : TF-IDF + régression logistique.
- Texte amélioré : embeddings LSA + classificateur LR (l'alternative « embeddings + classificateur » autorisée à la place de DistilBERT).
- URL : features lexicales avec XGBoost. L'onglet ISCX exécute **un benchmark distinct** de 79 variables numériques.
- Fusion : score pondéré et ablation texte / URL / fusion ; explications et PDF.
- Évaluation : Macro-F1, Recall phishing, FPR, PR-AUC, matrices et jeux test indépendants du train.
- Technologies : Python, scikit-learn, BeautifulSoup, `tldextract` (regroupement hors ligne), FastAPI, Streamlit et HTML/CSS/JS.

### DistilBERT (expérience complémentaire à exécuter sur GPU)

Le modèle LSA + LR reste le modèle NLP principal déjà entraîné et mesuré. Le notebook `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` permet de fine-tuner DistilBERT sur Google Colab (GPU recommandé), avec split 70/15/15, sélection sur validation et test final séparé. Le ZIP actuel contient le code et le notebook, **pas encore les poids ni les métriques DistilBERT** : ils seront ajoutés après l'exécution réelle du notebook. Le score DistilBERT s'affiche comme comparaison complémentaire si les poids sont présents localement; il ne modifie pas le score fusionné principal avant validation.

### Datasets : ce qui a vraiment été évalué

- Emails : Nazario_5 Zenodo; labels 0/1; source et contrôles dans `data/provenance.json`.
- URLs brutes : corpus Kaggle déclaré (modèle URL direct, validation par domaine dans `docs/EVALUATION_DOMAINES_URL_REELLES.json`).
- ISCX-URL2016 : CSV d'origine transmis via le répertoire CIC/UNB, 79 variables numériques, XGBoost évalué dans `models/iscx_feature_benchmark/`; données **sans URL brutes**. Ce benchmark ne permet pas à lui seul d'évaluer l'indépendance par domaine, et n'est **pas** utilisé directement pour l'URL saisie dans l'app.

La validation croisée répétée (4 plis × 10) sur les 128 couples ne montre pas de gain moyen de Macro-F1 au seuil 0,5, mais la PR-AUC moyenne de la fusion est supérieure à celle du texte seul. La petite taille et le recouvrement de domaines sont explicitement signalés dans `docs/VALIDATION_FUSION_CV.md`. L'audit de cohérence des labels ne certifie pas la vérité historique de chaque URL.

## Tests et documents

- `TESTER_WINDOWS.bat` pour la suite existante (FastAPI/ML).
- Dernière vérification dans l’environnement de préparation : `python -m pytest -q` → 51 tests réussis; Streamlit doit encore être lancé sur le PC Windows.
- `python -m pytest tests -q` pour les tests automatisés.
- `docs/Rapport_PhishFusion_AI_EMSI_FINAL.pdf` et `docs/Presentation_PhishFusion_AI_EMSI_FINAL.pptx`.
- `notebooks/PhishFusion_AI_DistilBERT_Training.ipynb` pour l'entraînement DistilBERT sur Colab.
- `data/audit_manuel_echantillon.csv` + `docs/REVUE_MANUELLE_DATASET.md` : pré-audit IA de 80 exemples; validation humaine des cas incertains/désaccords encore requise.
- `docs/AUDIT_PROVENANCE_LICENCES.md` pour les sources et licences; la vérification Kaggle/ISCX reste à confirmer avant redistribution publique.
- `docs/EXIGENCES_EMSI_V5.md` pour la conformité, `docs/DEMONSTRATION_7_MINUTES_V5.md` pour la soutenance.

**Sécurité :** prototype local pédagogique, non passerelle de protection e-mail ; aucune URL soumise n'est visitée, ni résolution DNS.

---

# PhishFusion AI — Projet EMSI, version de remise (2026–2027)

**Étudiants : Ahmed FATIH, Yahya NORRI**  
**Encadrant : Moumen Idrissi**  
**Classe : 5CIRA-G1 · Projet 03**

Application locale HTML/CSS/JavaScript classique (sans Gradio) avec FastAPI, parsing `.eml`, analyse texte et URL, fusion de scores, analyse CSV et PDF. Benchmark ISCX-URL2016 numérique à 79 variables **distinct de l’analyse d’URL saisies**.


## Mise à jour : modèle réel intégré (17 novembre 2026)
Le fichier `models/bundle.joblib` provient maintenant de l'entraînement fourni directement par les étudiants ; sa taille est d'environ 11 Mo, avec les CSV et les métriques réellement déclarées. **Aucune importation de V4 n'est nécessaire** pour démarrer ce paquet. Le lanceur vérifie les empreintes avant d'ouvrir l'interface. N'exécutez pas le bouton d'importation d'anciens modèles par défaut. Voir `docs/SYNTHESE_FINALE_SCIENTIFIQUE.md` et `models/RECEPTION_MODELE_REEL.json`.

La validation d'URL par groupes de domaines sur des URL brutes a été exécutée : `docs/EVALUATION_DOMAINES_URL_REELLES.json`, 9 933 URL test, 0 groupe en commun, 78,39 % d'Accuracy et 26,18 % de FPR. Ce test concerne le corpus Kaggle et **pas** les données numériques ISCX.

## Démarrer (Windows 10)

1. Extrayez `PhishFusion_AI_EMSI_FINAL.zip` dans `Téléchargements`.
2. Aucun autre dossier n’est nécessaire : le modèle réellement entraîné, les métriques et les CSV sont déjà contenus dans cette remise.
3. Fermez l’application précédente avec `Ctrl+C` dans la console, puis double-cliquez sur `LANCER_WINDOWS.bat`.
4. Quand la console affiche `Uvicorn running on http://127.0.0.1:7860`, ouvrez http://127.0.0.1:7860 dans Chrome.
5. Contrôlez le badge du modèle : `Modèle entraîné sur corpus publics`. Les fichiers du modèle réel et les CSV sont déjà inclus ; leur intégrité est vérifiée au lancement.

Le lanceur vérifie le modèle réellement entraîné embarqué et les empreintes des CSV. Conservez les anciens dossiers uniquement comme sauvegarde. Ne chargez jamais de modèles joblib provenant de tiers non fiables.

## Parcours de démonstration (7 minutes)

- **Analyser un e-mail** : exemples fictifs légitime puis phishing ; texte, URL, `.eml`, résultats, indices et PDF.
- **Analyse CSV** : fichier `examples/test_emails.csv`, puis export CSV.
- **Comparaison des modèles** : Accuracy, Macro-F1, Recall, FPR, PR-AUC, ablation.
- **Benchmark ISCX** : exemple `models/iscx_feature_benchmark/examples_test_features.csv`. 79 variables numériques, jamais une URL brute.
- **Méthodologie** : limites, preuve du dataset, reproductibilité et API `/docs`.

## Preuves scientifiques et limites

**Corpus texte / URL saisis (V4 observée) :** `models/metrics_V4_observed.json` + `data/provenance_V4_observed.json`. Les métriques ont été fournies par l’étudiant après entraînement sur son PC. Pas d’audit individuel complet des annotations, séparation indépendante par campagne non établie. La fusion a la même Accuracy et le même Macro-F1 que texte seul sur les 128 couples disponibles.

**ISCX-URL2016 (benchmark numérique) :** `data/raw/iscx2016/All.csv`, `Phishing.csv`, `All_BestFirst.csv` ; modèle XGBoost JSON dans `models/iscx_feature_benchmark/`, benchmark dans `benchmark_metrics.json`. Les fichiers ont été transmis avec une capture du portail CICResearch (17 novembre 2026), référence UNB : https://www.unb.ca/cic/datasets/url-2016.html. L’empreinte SHA256 locale de chaque CSV et la capture se trouvent dans `docs/preuves/`. La capture documente le téléchargement mais ne constitue pas une preuve cryptographique des fichiers ; les données ne contiennent pas d’URL brutes ni de domaines permettant un split par domaine.

**Test ISCX :** déduplication avant split stratifié 80/20 (seed 42), classes `benign` et `phishing` seulement. XGBoost ≈98,58 % Accuracy sur 2 965 lignes de test ; validation par domaine, campagne ou période **non démontrée**. Ce modèle **ne remplace pas** le classifieur lexical d’URL de l’application.

## Contenu

- `web/` : `index.html`, `static/style.css`, `static/app.js` ; interface simple et responsive.
- `server.py`, `app.py`, `src/` : FastAPI, modèles, parsing et PDF.
- `models/` : modèle réellement entraîné reçu, empreintes vérifiées, métriques et benchmark numérique XGBoost.
- `data/` : CSV ISCX reçus et exemples fictifs.
- `docs/` : rapport PDF (12 pages), PowerPoint, script de soutenance, preuve de provenance, guide Windows, audit et conformité.
- `tests/` : tests automatisés. Exécutez `TESTER_WINDOWS.bat`.
- `scripts/benchmark_iscx_features.py` : reproduit l’entraînement du benchmark sur All.csv (ne modifie pas le classifieur URL en direct).

## Règles de sécurité

Pas de réseau sortant lors de l’analyse, aucune visite ni résolution de liens. Ne pas charger de vrais e-mails privés dans une démonstration publique. Le système produit des scores indicatifs non calibrés, n’analyse pas les pièces jointes et n’est pas un dispositif de protection en production.

## Sources

1. EMSI, Projet 03 PhishFusion AI, cahier des charges 2026–2027, p. 5–6.
2. UNB/CIC, ISCX-URL2016 : https://www.unb.ca/cic/datasets/url-2016.html.
3. Champa, Rabbi, Zibran, *Phishing Email Curated Datasets*, Zenodo 8339691.
4. Kaggle, *Malicious URLs Dataset* (corpus V4 distinct de la banque ISCX numérique).

## Contrôles scientifiques complémentaires (17/11/2026)

- `CONTROLER_LABELS_ISCX_WINDOWS.bat` : audit **effectivement exécuté** sur les CSV ISCX, 15 367 vecteurs binaires, 544 doublons numériques, **0 contradiction exacte de classe**. Preuve dans `docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json` ; l'audit n'atteste pas la véracité sémantique de chaque URL d'origine, absente de ces CSV.
- `VALIDER_DOMAINES_WINDOWS.bat` : récupère le corpus `data/urls_reelles.csv` de V4 si disponible et entraîne/evalue un modèle URL lexical avec domaines disjoints, résultat écrit dans `docs/EVALUATION_DOMAINES_URL_REELLES.json`. Cette étape ne s'applique pas au benchmark ISCX 79 features et n'est pas déclarée exécutée en absence de source brute.
- Documentation : `docs/VALIDATION_SCIENTIFIQUE_EXPLICATIVE_FR.md`, `docs/ANNEXE_AUDIT_LABELS_ET_DOMAINES.pdf`.
