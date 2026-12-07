# Journal d’utilisation de l’IA

## Cadre

L’utilisation de l’IA pour ce projet a été autorisée par le formateur. Ce journal décrit les interventions réalisées afin de garder une trace honnête du travail.

Outil principal : **Hermes Agent**.

L’IA a servi à proposer une architecture simple, produire du code sous la direction de l’étudiant, écrire et exécuter des tests, repérer des erreurs, vérifier la sécurité et préparer la documentation. Les choix fonctionnels, l’autorisation de continuer et les demandes de commit/push ont été donnés par l’utilisateur.

Aucun mot de passe, jeton ou clé secrète réel n’est enregistré dans ce dépôt.

## 5 décembre 2026 — jour 1

- lecture des maquettes et du schéma conceptuel ;
- création de la structure Django ;
- création des modèles `Restaurant`, `Slot` et `Reservation` ;
- ajout des validations de capacité, durée, chevauchement et statuts ;
- création des migrations et configuration de l’administration ;
- écriture et exécution des premiers tests.

Commit : `11b06b6` — `jour 1 : structure django et modeles`.

## 5 décembre 2026 — jour 2

- création du parcours public ;
- affichage du restaurant, des dates et des créneaux ;
- création du formulaire de réservation ;
- ajout de la confirmation et de la référence publique ;
- vérification des erreurs de capacité et des pages publiques.

Commit : `6ad7200` — `jour 2 : reservation publique`.

## 5 décembre 2026 — jour 3

- ajout de la connexion Django du restaurateur ;
- création du tableau de bord protégé ;
- ajout du détail privé d’une demande ;
- ajout de l’acceptation et du refus par requêtes `POST` ;
- tests d’authentification, de permissions et d’isolation entre restaurateurs.

Commit : `22f26a5` — `jour 3 : espace restaurateur`.

## 5 décembre 2026 — jour 4

- création de la recherche publique par référence ;
- normalisation de la référence en majuscules ;
- ajout du suivi et de l’annulation ;
- application de la règle des 24 heures ;
- tests des références inconnues et de l’absence de divulgation des coordonnées.

Commit : `b21dbea` — `jour 4 : suivi et annulation`.

## 5 décembre 2026 — jour 5

- audit des règles J+14, H-3 et H-24 ;
- renforcement des références publiques avec 16 caractères aléatoires ;
- ajout de tests CSRF, permissions et méthodes HTTP ;
- ajout des réglages de sécurité pilotés par l’environnement ;
- contrôle responsive à 390 pixels ;
- vérification dans un clone propre du dépôt ;
- recette indépendante : 36 tests réussis, verdict `VALIDÉ`.

Commit : `5ab1d80` — `jour 5 : tests et securite`.

## 7 décembre 2026 — jour 6

- comparaison de l’application avec la maquette de gestion restaurateur ;
- ajout de la liste des créneaux ;
- ajout du formulaire de création ;
- ajout de l’activation et de la désactivation par `POST` ;
- tests de date passée, chevauchement, propriété, CSRF et accès protégé ;
- recette indépendante : 45 tests réussis, verdict `VALIDÉ`.

Commit : `3a11d21` — `jour 6 : gestion des creneaux`.

## 7 décembre 2026 — jour 7

- ajout d’une commande reproductible de données de démonstration ;
- vérification qu’aucun mot de passe de démonstration n’est versionné ;
- rédaction du README ;
- rédaction du présent journal ;
- préparation du scénario de recette, de démonstration et des captures ;
- préparation de la vérification finale du dépôt distant dans un clone propre après le commit et le push.

Le hash du commit du jour 7 est visible dans l’historique Git final.

## Méthode de contrôle

Pour chaque étape de développement :

1. un test a été ajouté ou un contrôle reproductible a été défini ;
2. le défaut ou la fonctionnalité manquante a été constaté ;
3. une correction minimale a été appliquée ;
4. les tests ciblés puis toute la suite ont été exécutés ;
5. une recette indépendante a donné un verdict ;
6. le travail a été commité et poussé séparément.

Les sorties réelles de tests et l’historique Git permettent de vérifier ces étapes.
