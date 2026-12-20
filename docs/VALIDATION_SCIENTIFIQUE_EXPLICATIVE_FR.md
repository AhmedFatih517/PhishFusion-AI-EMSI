# PhishFusion AI – note finale sur les deux points scientifiques (17 novembre 2026)

**Étudiants : Ahmed FATIH, Yahya NORRI – Encadrant : Moumen Idrissi.**

## 1. Audit des labels : contrôles de cohérence réalisés

L'audit a été **exécuté** sur `data/raw/iscx2016/All.csv` et `Phishing.csv`, sans visite de lien. Il relève :

- `All.csv` : **36 707 lignes, 79 caractéristiques numériques et une classe**.
- Étiquettes recensées : benign 7 781, phishing 7 586, defacement 7 930, malware 6 712, spam 6 698.
- `Phishing.csv` : **15 367 lignes**, intégralement retrouvées dans `All.csv`, avec la même structure et uniquement **7 781 benign + 7 586 phishing**.
- Dans le sous-ensemble binaire : **544 doublons de vecteurs numériques**, **zéro vecteur numérique identique portant deux labels contradictoires**.
- Sur les cinq classes de `All.csv` : **9 754 lignes de caractéristiques répétées**, **zéro vecteur strictement identique avec deux classes distinctes**.
- **Spam, malware et defacement ne sont pas assimilés à phishing**.

Ces vérifications démontrent la **cohérence interne de la taxonomie et des doublons exacts**. Elles ne démontrent **pas** que chaque annotation originale est vraie : les CSV ne contiennent pas les URL brutes, qui sont nécessaires pour contrôler leur contexte d'origine. Une revue manuelle « complète » de chaque label est donc impossible avec ces seuls fichiers. Le cahier EMSI demande une **cohérence des modalités et labels**, pas une annotation manuelle exhaustive de toutes les lignes.

**Preuve reproductible :** `docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json` (hash SHA256 de chaque source), obtenu en lançant `CONTROLER_LABELS_ISCX_WINDOWS.bat`.

## 2. Validation indépendante par domaine : deux protocoles distincts

1. **Modèle URL brut V4** (Kaggle, distinct d'ISCX) : son code d'entraînement utilise `GroupShuffleSplit` avec des groupes de domaine approximatifs (`src/quality.py`). Dans `metrics_V4_observed.json`, 9 933 URL de test et ce protocole sont déclarés. Sans le fichier source brut `data/urls_reelles.csv`, on ne peut pas recalculer ici l'indépendance des groupes et ses métriques. Le fichier `VALIDER_DOMAINES_WINDOWS.bat` est prévu pour le faire **sur le PC où se trouvent ces URL** et créer `docs/EVALUATION_DOMAINES_URL_REELLES.json` si et seulement si le test est effectué.
2. **Benchmark ISCX de 79 features numériques** : aucune URL brute, aucun nom de domaine, aucune date/campagne dans ces CSV. Un test indépendant **par domaine sur ISCX est mathématiquement non vérifiable** ; on ne peut reconstruire un domaine à partir d'une longueur, d'une entropie et d'autres statistiques. Le benchmark est honnêtement décrit comme une séparation aléatoire stratifiée après déduplication, non comme un group split.

**Important :** en l'absence d'un nouveau corpus brut, on ne peut pas déclarer « validation par domaine ISCX terminée ». La bonne pratique scientifique consiste à écrire cette limite explicitement ; des résultats inventés seraient moins acceptables qu'une limite méthodologique justifiée.

## 3. État final vis-à-vis de la fiche EMSI (pages 5–6)

Les fonctionnalités obligatoires sont disponibles : parsing `.eml`, extraction URL passive, scores texte/URL, fusion, explications, rapport PDF, interface et API. La baseline TF-IDF/LR et l'approche NLP améliorée LSA/LR ont été comparées ; le modèle URL XGBoost a été évalué. Accuracy, Macro-F1, Recall phishing, FPR, PR-AUC et ablation texte/URL/fusion sont documentés. La fusion ne démontre pas de gain de Macro-F1 sur les 128 paires observées.

La fiche professorale ne dit pas qu'il faut **garantir** une amélioration de la fusion, ni vérifier manuellement toutes les lignes, ni réaliser obligatoirement un split par domaine pour le benchmark numérique. Les **limites documentées font partie de l'évaluation scientifique**. Il reste néanmoins recommandé d'exécuter `VALIDER_DOMAINES_WINDOWS.bat` sur le jeu d'URL brut V4 avant la remise, s'il est encore accessible sur ce PC.

## 4. Comment exécuter les contrôles en une fois sur Windows

1. Décompresser `PhishFusion_AI_EMSI_FINAL.zip` dans `Téléchargements`, sans supprimer `PhishFusion_AI_V4`.
2. Double-cliquer sur `CONTROLER_LABELS_ISCX_WINDOWS.bat`. Lire `docs/AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json`.
3. Si `PhishFusion_AI_V4/data/urls_reelles.csv` est toujours disponible, double-cliquer sur `VALIDER_DOMAINES_WINDOWS.bat` ; le script copie les données locales et recalcule l'Accuracy, Macro-F1, Recall, FPR et PR-AUC sur des domaines disjoints.
4. Si le script refuse de fonctionner faute de `urls_reelles.csv`, **ne pas citer de résultat de validation par domaine non calculé**. Le benchmark ISCX et les autres modules restent présentables avec leurs limites.

Aucun script n'ouvre ni ne visite les URL du corpus.
