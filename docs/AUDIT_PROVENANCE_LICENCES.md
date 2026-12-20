# Audit de provenance et de licences — PhishFusion AI

Date de préparation : 17 décembre 2026

## 1. Corpus e-mail

- **Source utilisée :** `Nazario_5.csv`, issu du dépôt Zenodo *Phishing Email Curated Datasets*, DOI `10.5281/zenodo.8339691`.
- **Auteurs à créditer :** Arifa Islam Champa, Md Fazle Rabbi et Minhaz Fahim Zibran.
- **Licence indiquée :** Creative Commons Attribution 4.0 International (CC BY 4.0), référencée par le NLM Dataset Catalog pour ce dépôt.
- **Attribution :** citer le dépôt Zenodo et les travaux des auteurs. Ne pas retirer la provenance dans une redistribution.
- **Préparation PhishFusion :** 2 918 messages conservés pour l'entraînement texte; 1 522 labels phishing et 1 396 labels légitimes. Le mapping source `0=legitimate`, `1=phishing` est utilisé. Les labels individuels n'ont pas tous été réannotés indépendamment.
- **Précaution :** les e-mails historiques peuvent contenir des adresses, identifiants ou mots de passe d'exemple. Ne pas publier le corpus brut. Le pipeline DistilBERT masque en mémoire les identifiants, mots de passe et adresses e-mail avant tokenisation; le CSV source reste inchangé.

Références :
- https://zenodo.org/records/8339691
- https://doi.org/10.5281/zenodo.8339691
- https://datasetcatalog.nlm.nih.gov/dataset?q=0002120019

## 2. Corpus URL

- **Source utilisée :** Manu Siddhartha, *Malicious URLs dataset*, Kaggle, `sid321axn/malicious-urls-dataset`.
- **Classes d'origine :** benign, phishing, defacement et malware. PhishFusion conserve uniquement benign et phishing pour le classifieur binaire; malware et defacement ne sont pas assimilés au phishing.
- **Licence :** les métadonnées publiques indexées de ce dataset le répertorient comme **CC0 / Public Domain**. La page Kaggle officielle n'a pas exposé son champ de licence dans la consultation automatisée de cette préparation. Avant une redistribution publique des données brutes, vérifier le champ « License » directement sur la fiche Kaggle et conserver une capture dans `docs/preuves/`.
- **Préparation PhishFusion :** échantillonnage équilibré de 18 000 URL phishing et 18 000 URL benign avant nettoyage/déduplication; les URL ne sont jamais visitées ni résolues.

Références :
- https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset
- https://nichedb.dev/i/752355781
- https://github.com/amazon-science/fraud-dataset-benchmark

## 3. ISCX-URL2016

- **Source :** Canadian Institute for Cybersecurity / University of New Brunswick, page officielle ISCX-URL2016.
- **Usage dans ce projet :** benchmark séparé sur 79 caractéristiques numériques déjà fournies; les CSV présents ne contiennent pas les URL originales.
- **Limite de licence :** la page officielle consultée décrit le dataset et demande de citer la publication, mais ne présente pas de licence de redistribution explicite dans la fiche consultée. Conserver la citation académique et ne pas republier les fichiers bruts hors du cadre autorisé sans confirmation des conditions auprès du fournisseur.
- **Limite méthodologique :** pas de split par domaine ni de réannotation sémantique possibles sur des vecteurs numériques sans URL ni domaine.

Références :
- https://www.unb.ca/cic/datasets/url-2016.html
- Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N. et Ghorbani, A. A. (2016), “Detecting Malicious URLs Using Lexical Analysis”, Network and System Security, pp. 467–482.

## 4. Modèle DistilBERT

- **Checkpoint de départ :** `distilbert/distilbert-base-uncased`.
- **Licence affichée sur la Model Card Hugging Face :** Apache-2.0.
- **Utilisation :** fine-tuning local/Colab sur le corpus e-mail fourni; inclure la référence au modèle et à sa licence avec les poids entraînés.
- **Limite linguistique :** checkpoint anglais uncased; les performances ne doivent pas être présentées comme validées pour le français ou le multilingue.

Références :
- https://huggingface.co/distilbert/distilbert-base-uncased
- Sanh, V. et al. (2019), “DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter”, arXiv:1910.01108.

## 5. Code et dépendances

- Le dépôt PhishFusion ne déclare pas actuellement de licence open-source pour le code étudiant. Ne pas ajouter une licence MIT/GPL par supposition; les auteurs conservent les droits sur leur code tant qu'une licence n'est pas choisie.
- Les bibliothèques listées dans `requirements.txt` et `requirements_transformers.txt` conservent leurs licences respectives. Pour une publication logicielle, générer un inventaire de dépendances et de licences dans l'environnement final (par exemple avec `pip-licenses`).

## 6. État de l'audit manuel

Un échantillon redigé de 80 lignes est pré-annoté dans `data/audit_manuel_echantillon.csv`. Le classeur `docs/AUDIT_MANUEL_80_EXEMPLES_PREAUDIT_IA.xlsx` présente les 80 lignes, un résumé et les cas à confirmer.

**Statut : pré-audit IA effectué; revue humaine non terminée.** Le pré-audit laisse 14 cas `uncertain` et 5 désaccords potentiels avec les labels source (19 cas à confirmer). Une corroboration externe a renforcé E-P-08 (RAM), sans remplacer la validation humaine; détails et sources dans `docs/RESULTATS_PREAUDIT_IA.md`. Une annotation par IA ne doit pas être présentée comme une validation humaine. Pour les URL, ne pas ouvrir les liens; une annotation lexicale seule ne prouve pas l’état historique de la destination.

## Conclusion

La provenance des corpus et la licence du modèle DistilBERT sont documentées. La licence Kaggle doit être confirmée sur la page originale avant redistribution publique, les conditions ISCX doivent être respectées, et la revue humaine de l'échantillon reste à signer par les étudiants ou l'encadrant.
