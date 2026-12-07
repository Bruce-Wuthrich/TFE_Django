from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "reservations"

urlpatterns = [
    path("", views.home, name="home"),
    path("suivi/", views.tracking, name="tracking"),
    path(
        "connexion/",
        auth_views.LoginView.as_view(
            template_name="reservations/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="logout"),
    path("gestion/", views.dashboard, name="dashboard"),
    path("gestion/creneaux/", views.slot_list, name="slot_list"),
    path("gestion/creneaux/ajouter/", views.slot_create, name="slot_create"),
    path(
        "gestion/creneaux/<int:slot_id>/changer-etat/",
        views.slot_toggle,
        name="slot_toggle",
    ),
    path(
        "gestion/reservation/<int:reservation_id>/",
        views.manager_reservation_detail,
        name="manager_reservation_detail",
    ),
    path(
        "gestion/reservation/<int:reservation_id>/accepter/",
        views.accept_reservation,
        name="accept",
    ),
    path(
        "gestion/reservation/<int:reservation_id>/refuser/",
        views.refuse_reservation,
        name="refuse",
    ),
    path("reserver/<int:slot_id>/", views.book, name="book"),
    path(
        "reservation/<str:reference>/",
        views.reservation_detail,
        name="reservation_detail",
    ),
    path(
        "reservation/<str:reference>/annuler/",
        views.cancel_reservation,
        name="cancel",
    ),
]
