from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from reservations.models import Reservation, Restaurant, Slot


class Command(BaseCommand):
    help = "Crée des données de démonstration reproductibles."

    @transaction.atomic
    def handle(self, *args, **options):
        user, created = get_user_model().objects.get_or_create(
            username="demo_restaurateur",
        )
        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])

        restaurant, _ = Restaurant.objects.update_or_create(
            owner=user,
            defaults={
                "name": "Bistro Horizon",
                "address": "12 rue Exemple, 1050 Ixelles",
                "phone": "+32 2 000 00 00",
                "email": "contact@example.test",
                "capacity": 30,
                "active": True,
            },
        )

        Reservation.objects.filter(slot__restaurant=restaurant).delete()
        restaurant.slots.all().delete()

        today = timezone.localdate()
        slots = [
            Slot.objects.create(
                restaurant=restaurant,
                date=today + timedelta(days=day),
                start_time=time(12, 0),
                end_time=time(22, 0),
            )
            for day in range(1, 15)
        ]

        samples = [
            (slots[1], "Alice", "Martin", 2, Reservation.Status.PENDING),
            (slots[1], "Karim", "Diallo", 4, Reservation.Status.ACCEPTED),
            (slots[2], "Sofia", "Peeters", 3, Reservation.Status.REFUSED),
            (slots[3], "Lucas", "Bernard", 2, Reservation.Status.CANCELLED),
        ]
        for index, (slot, first_name, last_name, party_size, status) in enumerate(
            samples,
            start=1,
        ):
            Reservation.objects.create(
                slot=slot,
                first_name=first_name,
                last_name=last_name,
                email=f"client{index}@example.test",
                phone=f"+32 470 00 00 0{index}",
                party_size=party_size,
                status=status,
            )

        self.stdout.write(self.style.SUCCESS("Données de démonstration créées."))
        self.stdout.write("Utilisateur : demo_restaurateur")
        self.stdout.write(
            "Définis son mot de passe avec : python manage.py changepassword "
            "demo_restaurateur"
        )
