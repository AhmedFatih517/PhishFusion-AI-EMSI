# Résultats du pré-audit IA — échantillon de 80 exemples

Date de mise à jour : 17 décembre 2026

Portée : pré-annotation IA des 80 exemples rédigés; aucune URL de l'échantillon n'a été ouverte. Des sources publiques de référence ont été consultées séparément, sans visiter les URL de l'échantillon.

## Résultats mis à jour

- 80 exemples examinés (40 e-mails, 40 URL).
- 14 cas `uncertain`.
- 5 désaccords potentiels avec le label source, tous dans l'échantillon URL.
- 19 cas restent à confirmer humainement.
- Accord descriptif avec le label source parmi les cas pré-annotés résolus : **61/66 (92.4 %)**.

Cette concordance n'est ni l'accuracy d'un modèle, ni une validation indépendante humaine. Le champ `reviewer` reste volontairement `Pré-audit IA (ChatGPT) – validation humaine requise`.

## Corroborations externes ajoutées

### E-P-08 — notification RAM, suivi RL001097064

Le numéro de suivi unique `RL001097064` apparaît dans le Phish Bowl du CSIRT de l'Université du Cap, qui recense un message RAM portant ce numéro (3 novembre 2022). Une analyse publique d'une fausse notification RAM décrit le même numéro et des frais de livraison de 16,13 R. La correspondance renforce fortement le classement `phishing` proposé pour E-P-08. Les en-têtes complets et l'URL du bouton ne sont toutefois pas disponibles dans l'extrait; la revue humaine reste requise.

Sources :
- University of Cape Town CSIRT, UCT Phish Bowl : https://csirt.uct.ac.za/awareness/uct-phish-bowl
- PCrisk, RAM - Gift Parcel Delivery Email Scam : https://www.pcrisk.com/removal-guides/35093-ram-gift-parcel-delivery-email-scam

### U-P-16 — suegovariancancerrace.com

Le domaine apparaît dans une liste intitulée « Botnet C&C Domain Definitions » d'un mémoire de Botho University (2019, p. 52). C'est un indice d'association à une infrastructure malveillante, mais cela ne prouve pas à lui seul que l'URL est spécifiquement une URL de phishing. Le statut reste donc `uncertain` (confiance moyenne), plutôt que d'assimiler automatiquement C2 et phishing.

Source : https://repository.bothouniversity.ac.bw/server/api/core/bitstreams/a229dbe8-aae1-4ee6-ae1e-15e924abb051/content#page=52

### Désaccords U-P-06, U-P-08 et U-P-11

- U-P-06 (Intel) : l'URL exacte est citée dans les actes XML Prague 2010 comme référence vers un article Intel SOA Expressway; cela soutient l'hypothèse d'une page technique légitime.
- U-P-08 (ARNES) : des ressources institutionnelles slovènes identifient ARNES comme réseau académique et de recherche national; cela soutient l'identité légitime du domaine.
- U-P-11 (Sothink) : le domaine officiel documente des produits logiciels, dont DHTMLMenu; cela soutient la cohérence du domaine et du chemin produit.

Ces sources appuient la plausibilité de pages légitimes, mais ne permettent pas d'exclure une compromission historique ou une erreur de collecte. Les trois cas restent des désaccords à faire confirmer.

Sources :
- XML Prague 2010 proceedings : https://archive.xmlprague.cz/2010/files/XMLPrague_2010_Proceedings.pdf#page=32
- Citizen Science Network Slovenia, Partners : https://citizenscience.si/en/network/partners/
- Sothink, Order Help : https://www.sothink.com/purchase/orderhelp.htm

## Cas restant à confirmer

| ID | Type | Label source | Pré-audit IA | Motif principal |
|---|---|---|---|---|
| E-P-05 | email | phishing | uncertain | Annonce d’un changement d’abonnement OurTime et d’un débit de 174,43 $, avec invitation à se connecter pour annuler. Cela peut être une vraie notification transactionnelle ou un le… |
| E-P-19 | email | phishing | uncertain | Le message annonce une transaction Navy Federal et demande d’ouvrir une pièce jointe PDF. Sans pièce jointe, en-têtes ni adresse de l’expéditeur, impossible de distinguer notificat… |
| E-P-20 | email | phishing | uncertain | Notification Standard Bank avec lien de consultation d’un certificat et vérification OTP, mais l’extrait contient aussi un avertissement disant que la banque ne demande pas de donn… |
| U-B-01 | url | benign | uncertain | Nom de domaine correspondant à une entreprise de nettoyage, sans indice lexical évident de phishing. Domaine peu connu et aucune réputation/historique vérifié; ne pas conclure uniq… |
| U-B-04 | url | benign | uncertain | Domaine peu documenté et endpoint PHP avec paramètres de recherche. Le chemin seul ne prouve ni légitimité ni collecte d’identifiants. |
| U-B-18 | url | benign | uncertain | Domaine peu connu et chemin contenant un nom de personne. Aucune preuve lexicale suffisante; réputation et historique non vérifiés. |
| U-P-01 | url | phishing | uncertain | Domaine ddj.com et chemin d’article/architecture; aucun indicateur de vol d’identifiants visible. Statut historique de la page non vérifié. |
| U-P-02 | url | phishing | uncertain | Page personnelle hébergée sous centurytel.net, avec chemin météo. Pas de marque imitée ni de formulaire visible; un hébergement personnel peut toutefois être compromis. |
| U-P-03 | url | phishing | uncertain | Chemin extrêmement long et opaque avec répertoires imbriqués, donc suspect, mais aucun formulaire ou marque ciblée n’est visible dans l’URL seule. |
| U-P-05 | url | phishing | uncertain | Sous-domaine cs.uky.edu de l’Université du Kentucky et page personnelle. Aucun indice de connexion frauduleuse visible; une compromission historique ne peut pas être exclue. |
| U-P-06 | url | phishing | benign | software.intel.com et chemin d’article produit Intel cohérent. Aucun indicateur de collecte d’identifiants dans l’URL; désaccord potentiel avec le label source phishing, à vérifier… |
| U-P-07 | url | phishing | uncertain | Domaine aperiweb.eu et segment de chemin contenant une chaîne de type adresse e-mail. Élément atypique mais insuffisant pour conclure sans réputation ni contexte historique. |
| U-P-08 | url | phishing | benign | Domaine arnes.si associé au réseau académique/de recherche slovène et chemin /english/ de type page institutionnelle. Aucun indicateur de page de connexion frauduleuse visible; his… |
| U-P-11 | url | phishing | benign | Domaine sothink.com et chemin /product/dhtmlmenu/ cohérent avec une page produit logicielle. Aucun indicateur de vol d’identifiants visible; désaccord potentiel avec le label sourc… |
| U-P-12 | url | phishing | uncertain | Sous-domaine d’hébergement gratuit 000webhostapp.com avec nom auditdelivery. L’hébergement gratuit augmente le risque mais ne prouve pas le phishing sans contenu ni réputation. |
| U-P-16 | url | phishing | uncertain | Domaine inconnu sans marque, chemin ou paramètre révélateur. Les seuls mots du domaine ne suffisent pas à conclure. Le domaine figure dans une liste publiée intitulée « Botnet C&C … |
| U-P-17 | url | phishing | benign | Domaine d’une entreprise industrielle et chemin de documentation produit (/en_docs/prod_ueber.html). Aucun indicateur de collecte d’identifiants visible; désaccord potentiel avec l… |
| U-P-19 | url | phishing | uncertain | Hébergement universitaire gi.alaska.edu et chemin de page personnelle. Pas de marque ni de formulaire de connexion visible; une page personnelle peut être compromise, historique no… |
| U-P-20 | url | phishing | benign | Sous-domaine ps2.ign.com et chemin d’objet de jeu cohérent avec le site IGN. Aucun indice de connexion frauduleuse visible; désaccord potentiel avec le label source à vérifier hist… |

## Limites et décision méthodologique

1. Les extraits d'e-mails sont partiels : les en-têtes, pièces jointes et destinations exactes des liens ne sont pas tous disponibles.
2. Les URL restent neutralisées. Ne pas les ouvrir directement; utiliser uniquement des sources de réputation/archives approuvées par l'encadrant.
3. Une URL malveillante peut relever de malware ou de C2 sans être nécessairement du phishing. Les catégories ne doivent pas être confondues.
4. Les 5 désaccords avec le label source ne doivent pas être forcés en accord. Ils peuvent signaler des faux positifs de la source, une page compromise à une date donnée ou un contexte manquant.
5. Un étudiant ou l'encadrant doit vérifier les 19 cas en attente, remplacer le champ `reviewer` par son nom uniquement après vérification réelle, puis signer la revue.

**Statut : pré-audit IA enrichi par des sources externes; validation humaine non terminée.**
