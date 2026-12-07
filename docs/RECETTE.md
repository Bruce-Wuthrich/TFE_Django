# Guide de recette et de démonstration

## Préparation

Depuis la racine du projet :

```powershell
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py load_demo
.venv\Scripts\python.exe manage.py changepassword demo_restaurateur
.venv\Scripts\python.exe manage.py runserver
```

Choisir le mot de passe localement. Ne pas l’écrire dans le dépôt, une capture ou le journal d’IA.

## Contrôles automatiques

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.venv\Scripts\python.exe -m pip check
```

Résultats attendus :

- aucun problème Django ;
- tous les tests réussis ;
- aucune migration manquante ;
- aucune dépendance cassée.

## Scénario public

1. Ouvrir <http://127.0.0.1:8000/>.
2. Choisir la date d’un créneau créé par `load_demo`.
3. Vérifier l’horaire et les places restantes.
4. Cliquer sur le bouton de réservation.
5. Remplir tous les champs avec des données fictives.
6. Envoyer la demande.
7. Conserver la référence `RZV-...` affichée.
8. Ouvrir <http://127.0.0.1:8000/suivi/>.
9. Rechercher la référence en minuscules pour vérifier la normalisation.
10. Vérifier que le statut est « En attente » et qu’aucune coordonnée personnelle n’est affichée.
11. Annuler la demande si le créneau commence dans plus de 24 heures.
12. Vérifier que le statut devient « Annulée » et que les places sont libérées.

## Scénario restaurateur

1. Ouvrir <http://127.0.0.1:8000/connexion/>.
2. Se connecter avec `demo_restaurateur` et le mot de passe choisi localement.
3. Vérifier les compteurs et les quatre statuts de démonstration.
4. Ouvrir une demande en attente.
5. L’accepter ou la refuser.
6. Ouvrir « Créneaux ».
7. Vérifier que seuls les créneaux du restaurant sont visibles.
8. Ajouter un créneau futur de trois heures maximum.
9. Essayer un créneau qui chevauche un créneau existant et vérifier le message d’erreur.
10. Désactiver un créneau et vérifier qu’il disparaît du parcours public.
11. Réactiver le créneau.
12. Se déconnecter.

## Cas d’erreur à montrer

- référence inconnue : message générique sans donnée personnelle ;
- date après J+14 : aucun créneau public ;
- groupe supérieur aux places restantes : réservation refusée ;
- annulation à moins de 24 heures : action bloquée ;
- accès au tableau de bord sans connexion : redirection vers la connexion ;
- requête `GET` sur une action sensible : méthode refusée.

## Responsive et accessibilité

Vérifier au minimum à 390 pixels et sur écran large :

- aucun défilement horizontal ;
- boutons utilisables et lisibles ;
- labels visibles pour les formulaires ;
- navigation utilisable au clavier ;
- focus visible du navigateur ;
- messages d’erreur compréhensibles ;
- titres dans un ordre logique.

## Contrôle Git avant remise

```powershell
git status
git log --oneline --decorate -10
git remote -v
```

Résultats attendus :

- branche `main` ;
- aucun fichier modifié ou non suivi ;
- chaque jour apparaît dans un commit séparé ;
- `main` est synchronisée avec `origin/main`.
