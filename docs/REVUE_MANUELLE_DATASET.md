# Pré-audit des labels — procédure et statut

Le fichier `data/audit_manuel_echantillon.csv` contient 80 exemples échantillonnés avec seed 42 :
- 20 e-mails source `legitimate` et 20 e-mails source `phishing`;
- 20 URL source `benign` et 20 URL source `phishing`.

## État au 17 décembre 2026

Les colonnes `reviewer_label`, `confidence`, `evidence_notes` et `reviewer` ont été pré-remplies par un **pré-audit assisté par IA**. Le champ `reviewer` indique explicitement `Pré-audit IA (ChatGPT) – validation humaine requise`.

Résultats descriptifs :
- 80 exemples examinés;
- 14 cas `uncertain`;
- 5 désaccords potentiels avec le label source, tous dans l'échantillon URL;
- accord descriptif de 61/66 (92,4 %) sur les cas résolus.

Les IDs incertains et les désaccords sont détaillés dans `docs/RESULTATS_PREAUDIT_IA.md`, `docs/ANNEXE_PREAUDIT_IA.pdf` et l'onglet `À confirmer` du classeur Excel.

## Taxonomie

- `reviewer_label` : `legitimate` / `phishing` pour les e-mails; `benign` / `phishing` pour les URL; `uncertain` si les éléments ne suffisent pas.
- `confidence` : `high`, `medium` ou `low`.
- `evidence_notes` : indices textuels ou lexicaux qui justifient le pré-classement.
- `reviewer` : mentionne le pré-audit IA; un étudiant doit remplacer cette valeur par son nom uniquement après validation réelle.

## Règles de sécurité et de méthode

1. Ne jamais ouvrir les URL; elles sont neutralisées (`hxxp`, `[.]`).
2. Ne pas transformer un lien HTTP ou un nom de domaine étrange en preuve certaine de phishing.
3. Une URL bénigne dans un e-mail de phishing (ou l'inverse) est possible : distinguer le label de l'e-mail du label de l'URL.
4. Les exemples e-mail sont partiellement masqués pour éviter d'exposer des adresses et identifiants.
5. Conserver les désaccords et les cas `uncertain`; ne pas forcer une classe pour obtenir 100 % d'accord.

## Validation humaine encore nécessaire

Ce document ne déclare **pas** la revue humaine terminée. Un étudiant ou l'encadrant doit vérifier les cas listés dans l'onglet `À confirmer`, valider les éléments disponibles et signer la revue. L'accord de 92,4 % est une concordance descriptive entre les labels source et la pré-annotation IA; ce n'est ni l'accuracy du modèle, ni une validation indépendante humaine.
