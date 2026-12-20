# ISCX-URL2016 : compte rendu de vérification des fichiers fournis

**Étudiants** : Ahmed FATIH, Yahya NORRI — **Encadrant** : Moumen Idrissi — EMSI 5CIRA-G1.

## Fichiers lus le 16 novembre 2026

| Fichier | Lignes | Description |
|---|---:|---|
| `All.csv` | 36 707 | 79 colonnes de caractéristiques numériques + `URL_Type_obf_Type` |
| `Phishing.csv` | 15 367 | 7 781 `benign` et 7 586 `phishing` ; ne pas tout classer phishing |
| `All_BestFirst.csv` | 36 694 | 8 caractéristiques sélectionnées + `class` |

## Cohérence taxonomique

`All.csv` contient : **7,781 benign**, **7,586 phishing**, 6,698 spam, 6,712 malware, 7,930 defacement.

Le benchmark binaire conserve benign/phishing et exclut les trois autres catégories. Après déduplication de vecteurs numériques, il reste **14,823** échantillons uniques (544 répétitions supprimées).

## Mesures réellement calculées sur ce chargement

Split aléatoire stratifié **train 11,858 / test 2,965**, seed=42, après déduplication.

| Modèle | Accuracy | Macro-F1 | Recall phishing | FPR | PR-AUC |
|---|---:|---:|---:|---:|---:|
| Régression logistique | 96.02% | 96.02% | 96.40% | 4.35% | 99.38% |
| XGBoost | 98.58% | 98.58% | 98.71% | 1.54% | 99.89% |

**Matrice XGBoost [TN,FP;FN,TP]** : [[1470, 23], [19, 1453]].

Ces métriques **ne prouvent pas la performance sur de nouveaux domaines ou de nouvelles campagnes**. Les CSV ne contiennent ni domaines en clair, ni dates, ni textes d'URL : impossible de réaliser un véritable domain-group split ou de reconstituer à l'identique 79 caractéristiques pour une URL entrée par l'utilisateur.

## Architecture sans confusion

- Le mode **Analyse d'un e-mail** conserve son modèle URL lexical entraîné sur les URL brutes Kaggle et ses métriques V4. Aucune valeur ISCX ne lui est attribuée.
- L'onglet **Benchmark ISCX** sert uniquement à l'évaluation des 79 caractéristiques numériques. Il expose le modèle XGBoost dans un format natif JSON et permet de tester des lignes numériques CSV, sans ouvrir de lien.
- `Phishing.csv` et `All_BestFirst.csv` contiennent des échantillons qui recoupent `All.csv` et **ne sont pas des ensembles de test externes**.

## Traçabilité

SHA256:

- `All.csv` : `39bd96b0c4738daf7be9db7fb9561512afa5599ab34484aa5b7e70c1c55034c5`
- `Phishing.csv` : `99c732baf469f76fe7fa79e28291b3fb685d06b86e307f26ba09fd2ba7d8ae99`
- `All_BestFirst.csv` : `d2ca43bf280107f8f632a250ccdab289e33be32554c256e4a9f77eed13916eec`

La **capture du portail CICResearch fournie le 17 novembre 2026**, le lien exact du répertoire et les empreintes locales sont archivés dans `docs/preuves/`. Cela documente le chemin de téléchargement et la cohérence des CSV ; l'organisme n'a cependant fourni aucun hash officiel permettant une authentification cryptographique.

Sources scientifiques :
- UNB CIC : https://www.unb.ca/cic/datasets/url-2016.html
- Colorado Mesa University, réutilisation des 36 707 lignes et 79 caractéristiques : https://github.com/Colorado-Mesa-University-Cybersecurity/DeepLearning-MaliciousURLs

## Validation scientifique restant ouverte

1. Conserver la capture et l'URL exactes déjà archivées ; vérifier les conditions de licence du fournisseur.
2. Vérifier les labels à partir de données brutes originales quand disponibles : avec des caractéristiques seules, on ne peut pas vérifier visuellement les URL.
3. Réaliser un split indépendant par domaine, campagne et temps avec les URL brutes, lorsque possible.
4. Pour relier l'IA URL ISCX à l'analyse interactive, reproduire **exactement les 79 caractéristiques** sur des URL nouvelles, ou conserver un modèle lexical de URL brutes distinct, comme actuellement.
5. Retester la fusion sur un corpus e-mail/URL réellement apparié et indépendant des corpus d'entraînement.

## Exécuter sous Windows

1. Extraire ce ZIP ; laisser la version V4/V5 précédente pour l'import automatique du modèle live réel.
2. Ouvrir le dossier principal et double-cliquer sur `ENTRAINER_ISCX_NUMERIQUE_WINDOWS.bat` pour reproduire les mesures. Le script écrit uniquement dans `models/iscx_feature_benchmark/` et ne modifie pas `models/bundle.joblib`.
3. Double-cliquer sur `LANCER_WINDOWS.bat`, puis ouvrir http://127.0.0.1:7860 ; onglet **Benchmark ISCX**.
4. Dans cet onglet, importer `models/iscx_feature_benchmark/examples_test_features.csv` pour essayer les prédictions numériques.
