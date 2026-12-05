from django.urls import path

from . import views

app_name = "reservations"

urlpatterns = [
    path("", views.home, name="home"),
    path("reserver/<int:slot_id>/", views.book, name="book"),
    path(
        "reservation/<str:reference>/",
        views.reservation_detail,
        name="reservation_detail",
    ),
]
