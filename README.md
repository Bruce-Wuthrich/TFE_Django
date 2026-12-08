# Réservation à tout prix — TFE Django

Application web de réservation pour un restaurant. Le client réserve sans créer de compte. Le restaurateur se connecte pour gérer ses créneaux et traiter les demandes.

## Fonctionnalités

### Côté client

- consulter les créneaux disponibles par date ;
- réserver pour un groupe sans compte client ;
- recevoir une référence publique sécurisée ;
- suivre la réservation avec cette référence ;
- annuler en ligne si le délai de 24 heures est respecté.

### Côté restaurateur

- se connecter avec l’authentification Django ;
- consulter les réservations de son restaurant ;
- accepter ou refuser une demande en attente ;
- ajouter manuellement un créneau ;
- consulter, activer ou désactiver ses créneaux.

## Règles métier

- un seul restaurant par restaurateur dans le MVP ;
- capacité du restaurant supérieure à zéro ;
- nombre de personnes supérieur à zéro ;
- réservation autorisée d’aujourd’hui à J+14 ;
- réservation au moins trois heures avant le début ;
- annulation en ligne au moins 24 heures avant ;
- durée d’un créneau supérieure à zéro et au maximum dix heures ;
- aucun chevauchement entre les créneaux du même restaurant ;
- les réservations en attente et acceptées occupent les places ;
- les réservations refusées et annulées libèrent les places ;
- la capacité disponible ne peut pas être dépassée.

## Technologies

- Python 3.11 ;
- Django 5.2.20 ;
- SQLite pour le développement ;
- templates Django, HTML et CSS ;
- tests Django avec `TestCase`.

## Installation sous Windows

```powershell
git clone git@github.com:Bruce-Wuthrich/TFE_Django.git
cd TFE_Django
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
```

Aucun fichier `.env` n’est obligatoire en développement. Les variables de `.env.example` doivent être définies dans l’environnement du processus si elles sont utilisées ; le projet ne charge pas automatiquement un fichier `.env`.

## Données de démonstration

La commande suivante crée un restaurant, un créneau de 12 h à 22 h chaque jour pendant les 14 prochains jours et quatre réservations couvrant tous les statuts :

```powershell
.venv\Scripts\python.exe manage.py load_demo
```

Elle peut être relancée sans créer de doublons. Elle réinitialise uniquement les données liées à l’utilisateur `demo_restaurateur`.

Aucun mot de passe de démonstration n’est enregistré dans Git. Il faut le choisir localement :

```powershell
.venv\Scripts\python.exe manage.py changepassword demo_restaurateur
```

## Lancer le projet

```powershell
.venv\Scripts\python.exe manage.py runserver
```

Pages principales :

- accueil : <http://127.0.0.1:8000/> ;
- suivi public : <http://127.0.0.1:8000/suivi/> ;
- connexion : <http://127.0.0.1:8000/connexion/> ;
- tableau de bord : <http://127.0.0.1:8000/gestion/> ;
- créneaux du restaurateur : <http://127.0.0.1:8000/gestion/creneaux/> ;
- administration Django : <http://127.0.0.1:8000/admin/>.

## Tests et contrôles

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.venv\Scripts\python.exe -m pip check
```

Les tests couvrent les modèles, les règles de dates, la capacité, les permissions, le parcours public, l’espace restaurateur, les créneaux, CSRF et les méthodes HTTP.

## Configuration de production

Les noms des variables sont documentés dans `.env.example`. En production, il faut notamment définir :

- `DJANGO_SECRET_KEY` avec une valeur longue et secrète ;
- `DJANGO_DEBUG=False` ;
- `DJANGO_ALLOWED_HOSTS` ;
- les réglages HTTPS, cookies sécurisés et HSTS adaptés à l’hébergement.

Ne jamais ajouter une vraie clé secrète ou un mot de passe dans le dépôt.

## Structure principale

```text
config/                         configuration Django
reservations/models.py          modèles et règles métier
reservations/forms.py           formulaires publics et restaurateur
reservations/views.py           vues publiques et protégées
reservations/urls.py            routes de l’application
reservations/templates/         pages HTML
reservations/static/            feuille de styles
reservations/management/        commande de démonstration
reservations/tests.py           tests automatiques
conception/                     maquettes et schéma conceptuel
docs/                           documentation de remise et recette finale
```

## Documentation de remise

- [Journal d’utilisation de l’IA](docs/JOURNAL_IA.md)
- [Guide de recette et démonstration](docs/RECETTE.md)
- [Guide des captures d’écran](docs/CAPTURES.md)

## Sécurité et données locales

Les fichiers `.env`, `db.sqlite3`, `.venv`, les caches Python et les fichiers de couverture sont ignorés par Git. Les actions sensibles utilisent `POST` et une protection CSRF. Un restaurateur ne peut consulter ou modifier que les données de son propre restaurant.
