# PhishFusion AI — Feuille de route du cahier EMSI

| Semaine | Tâche officielle | État prouvé / restant |
|---|---|---|
| S1 | Spécifier formats et labels | Réalisé : texte, URL, .eml, CSV ; classes phishing/benign documentées |
| S2 | Assembler corpus et licences | Sources référencées, CSV ISCX numériques et preuve portail CIC + hashes ; licences et audit labels à approfondir |
| S3 | Baseline texte + URL | TF-IDF + LR, caractéristiques lexicales et XGBoost : code et mesures présentes |
| S4 | Modèle NLP amélioré | LSA/embeddings + classificateur (alternative acceptée à DistilBERT) |
| S5 | Fusion et comparaison | Score pondéré et ablation calculés ; **pas d'amélioration Accuracy/F1 observée** |
| S6 | Parser .eml + API | MIME parser et API locale FastAPI ; tests disponibles |
| S7 | Explications + sûreté URL | Signaux, liens défangués, aucun DNS ni URL visitée, rapport PDF |
| S8 | Tests cas limites/UI | HTML/CSS/JS, CSV, API et tests automatiques (42/42) ; audit de labels et robustesse scientifique à compléter |
| S9 | Démonstration comparative | 11 slides, 12 pages de rapport, scénarios fictifs et guide 7 minutes disponibles |

## À faire pour validation complète

- Les CSV numériques ISCX sont présents, source documentée via capture CIC ; vérifier leur licence, conserver le lien et les hashes locaux.
- Vérifier manuellement les labels d'un échantillon et documenter le protocole.
- Construire un test externe temporel / par campagnes et un jeu email+URL sans recouvrement de domaines ; relancer l'ablation.
- Les noms Ahmed FATIH, Yahya NORRI et Moumen Idrissi sont déjà renseignés.
