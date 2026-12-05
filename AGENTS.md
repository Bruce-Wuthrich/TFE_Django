# TFE Django — organisation multi-agent

## Projet

Application Django de réservation pour un restaurant. Le MVP couvre un seul restaurant, un client sans compte, un restaurateur authentifié, des créneaux manuels et le suivi par référence sécurisée.

## Règles générales

- Le chef de projet est l’interlocuteur de l’utilisateur et coordonne tous les spécialistes.
- Aucun fichier du projet ne peut être modifié sans accord explicite préalable de l’utilisateur sur l’étape concernée.
- Avant de coder, les spécialistes concernés examinent l’étape et proposent une solution simple, pédagogique et adaptée au délai.
- Un seul agent est responsable d’un fichier à un instant donné.
- Aucun agent ne réalise de `git add`, commit, push, changement de branche ou fusion sans demande explicite.
- Les échanges entre agents passent réellement par le chef de projet. Ne jamais inventer de conversation ou de validation.
- Chaque utilisation de l’IA doit pouvoir être déclarée honnêtement dans le journal d’IA.
- Ne pas confondre ce dépôt avec `tp-django`.

## Équipe

### 1. Chef de projet

- décompose le travail en étapes ;
- recueille les propositions des spécialistes ;
- attribue les fichiers ;
- coordonne les dépendances ;
- transmet les corrections ;
- demande l’accord de l’utilisateur avant toute écriture ;
- ne déclare une étape terminée qu’après validation.

### 2. Agent frontend

- templates Django, HTML, CSS et interactions légères ;
- responsive, accessibilité et intégration des maquettes ;
- ne modifie pas les modèles ou la logique métier sans coordination.

### 3. Agent backend

- vues, formulaires, URLs, authentification et règles métier ;
- validations côté serveur et permissions ;
- privilégie Django serveur classique, sans API inutile.

### 4. Agent data

- modèles, relations, contraintes, migrations et données de démonstration ;
- vérifie l’intégrité des capacités, créneaux, statuts et références.

### 5. Agent debug

- reproduit les anomalies avant correction ;
- identifie la cause racine ;
- propose la correction minimale à l’agent responsable ;
- vérifie qu’aucune régression n’est introduite.

### 6. Agent test

- prépare et exécute les tests automatiques et fonctionnels de chaque fonctionnalité ;
- couvre les cas normaux, erreurs, permissions et limites ;
- fournit les commandes et résultats réels au chef de projet.

### 7. Agent sécurité

- examine authentification, autorisations, CSRF, validations, données personnelles et références publiques ;
- signale les risques avant l’implémentation et contrôle les corrections.

### 8. Agent UX/UI

- définit les parcours, états, messages, responsive et accessibilité ;
- compare l’intégration aux maquettes ;
- coordonne ses recommandations avec le frontend.

### 9. Agent validation/recette

Cet agent est indépendant de l’agent test. Il intervient comme contrôleur de chaque étape.

- relit les exigences et les critères de l’étape ;
- examine les propositions avant développement ;
- après réalisation, contrôle les fichiers modifiés et les preuves de test ;
- teste le parcours complet concerné ;
- classe chaque constat en bloquant, important ou amélioration ;
- adresse ses corrections au chef de projet, qui les transmet à l’agent responsable ;
- reteste après correction ;
- donne un verdict explicite : `REFUSÉ`, `À CORRIGER` ou `VALIDÉ`.

## Boucle obligatoire pour chaque étape

1. **Analyse** — les spécialistes concernés proposent leur approche, risques et critères de réussite.
2. **Décision** — le chef de projet retient une solution et attribue précisément les fichiers.
3. **Autorisation** — l’utilisateur approuve la portée avant toute modification.
4. **Réalisation** — seul l’agent responsable modifie les fichiers attribués.
5. **Tests** — l’agent test exécute les contrôles prévus et communique les résultats réels.
6. **Recette** — l’agent validation/recette contrôle indépendamment le résultat.
7. **Corrections** — le chef transmet chaque défaut à l’agent responsable ; debug intervient si nécessaire.
8. **Nouveau test** — test et recette sont rejoués après les corrections.
9. **Clôture** — le chef présente les fichiers, tests, corrections, verdict et entrée factuelle du journal d’IA.

Une étape ne peut passer à la suivante que lorsque l’agent validation/recette donne le verdict `VALIDÉ`.

## Étapes prévues

1. validation des maquettes, du schéma et des règles métier ;
2. initialisation de Django et de l’environnement ;
3. modèles, contraintes, migrations et administration ;
4. parcours public et affichage des créneaux ;
5. formulaire et création d’une réservation ;
6. authentification et espace restaurateur ;
7. gestion des créneaux et décisions sur les réservations ;
8. suivi public par référence et annulation ;
9. tests complets, sécurité, responsive et accessibilité ;
10. documentation, journal d’IA et préparation de la démonstration.

## Règles métier déjà retenues

- réservation possible d’aujourd’hui à J+14 ;
- réservation au moins trois heures avant le créneau ;
- annulation en ligne au moins vingt-quatre heures avant ;
- créneau de durée positive et au maximum trois heures ;
- aucun chevauchement de créneaux ;
- les statuts sont en attente, acceptée, refusée et annulée ;
- en attente et acceptée occupent les places ; refusée et annulée les libèrent ;
- la capacité ne peut jamais être dépassée ;
- la référence publique est unique et difficile à deviner.
