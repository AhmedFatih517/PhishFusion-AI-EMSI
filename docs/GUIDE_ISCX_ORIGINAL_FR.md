# ISCX-URL2016 — obtention officielle, import et validation

**Statut au 16 novembre 2026 : original UNB NON FOURNI dans cette archive.**

Le site officiel : https://www.unb.ca/cic/datasets/url-2016.html
Lien de formulaire affiché par UNB : https://cicresearch.ca/CICDataset/ISCX-URL-2016/

L'interface du formulaire CIC affichait « Server error. Please try again later » pendant la vérification. L'archive ne contient donc **aucun CSV présenté comme provenant officiellement d'UNB**. Ne pas renommer un jeu Kaggle en ISCX.

## Ce que l'étudiant doit faire

1. Ouvrir le site UNB dans le navigateur et cliquer « Download this dataset ».
2. Renseigner personnellement le formulaire si le service fonctionne. Conserver sa preuve/source et lire la licence/conditions d'utilisation.
3. Extraire les fichiers téléchargés dans `data/raw/iscx2016/`.
4. Le script accepte soit deux fichiers URL brutes (`Benign_list_big_final.csv` et `phishing_dataset.csv`), soit un CSV combiné `ISCX-URL2016.csv` ayant une colonne `url` et une colonne `label`/`type`.
5. Double-cliquer `PREPARER_ISCX2016_WINDOWS.bat` : il prépare `data/urls_iscx2016.csv` et `data/iscx_import_provenance.json` et **n'ouvre aucun lien présent dans les CSV**.
6. Vérifier la source du fichier, les hashes, la licence, un échantillon manuel de labels et l'absence de fuite par domaines/campagnes. Le script **ne marque pas** le statut officiel confirmé.
7. Créer une provenance exacte et réentraîner uniquement après cet audit. Ne pas copier les scores Kaggle sur les résultats ISCX.

## Taxonomie exigée par EMSI

Pour l'analyse **phishing / légitime**, seuls les labels `phishing` et `benign` sont retenus. Les classes `spam`, `malware` et `defacement` sont exclues ; elles ne sont pas automatiquement converties en phishing.

## Preuve encore attendue

- Fichier(s) originaux UNB (ou accès officiel confirmé) ; nom de fichier et checksum SHA256 ; licence/source.
- Audit manuel d'échantillons et description des désaccords.
- Entraînement URL XGBoost et métriques sur un test indépendant, séparé par domaine/campagne.
- Nouvelle ablation texte seul, URL seule, fusion, sans doublons ou recouvrement de campagnes non documenté.
- Rapport et slides régénérés avec les **nouveaux** chiffres réellement mesurés.

**Ne présentez pas la copie Kaggle existante comme le dataset ISCX officiel.**

## Garde-fou avant l'entraînement

`ENTRAINER_REEL_WINDOWS.bat` exécute d'abord `scripts/verify_iscx_training.py`. Pour continuer, le fichier `data/provenance.json` doit contenir :

- `ISCX_2016_original_used: true` **seulement si la provenance UNB est vérifiée par l'étudiant**.
- `url_source` mentionnant UNB / ISCX, et `iscx_original_evidence` avec une preuve réelle de téléchargement.
- `label_audit_completed: true` **après revue manuelle**, jamais automatiquement.
- `prepared_checksums.url_SHA256` et `prepared_checksums.email_SHA256` cohérents avec les fichiers utilisés.

Générez les empreintes via `certutil -hashfile data\urls_iscx2016.csv SHA256` et la même commande pour `emails_reels.csv`. Tant que les preuves manquent, le système stoppe volontairement l'entraînement officiel, et conserve l'évaluation V4/Kaggle séparée.


## Cas des trois CSV fournis par les étudiants (novembre 2026)

`All.csv`, `Phishing.csv` et `All_BestFirst.csv` ne sont **PAS** des listes d'URL brutes. Ils contiennent des caractéristiques numériques de 79 variables (ou 8 variables sélectionnées). **N'utilisez pas `PREPARER_ISCX2016_WINDOWS.bat`** sur ces fichiers, car ce script est conçu pour d'autres formats d'URL brutes.

Un benchmark adapté et séparé a été ajouté :

1. Placez `All.csv` dans `data/raw/iscx2016/` (déjà inclus dans cette version).
2. Exécutez `ENTRAINER_ISCX_NUMERIQUE_WINDOWS.bat`.
3. Lancez `LANCER_WINDOWS.bat` et ouvrez l'onglet **Benchmark ISCX**.
4. Pour des résultats vérifiables et l'audit scientifique, consultez `docs/ISCX_DATASET_BENCHMARK_FR.md`.

La provenance officielle exacte doit être confirmée à partir du lien de téléchargement de la source, et non par le simple nom `All.csv`. Le classifieur en direct d'URL brutes reste séparé de ce benchmark de features.
