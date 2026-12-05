import secrets
from datetime import datetime, timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Restaurant(models.Model):
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="restaurant",
        verbose_name="restaurateur",
    )
    name = models.CharField("nom", max_length=120)
    address = models.CharField("adresse", max_length=255)
    phone = models.CharField("téléphone", max_length=30)
    email = models.EmailField("courriel")
    capacity = models.PositiveIntegerField(
        "capacité",
        validators=[MinValueValidator(1)],
    )
    active = models.BooleanField("actif", default=True)

    class Meta:
        verbose_name = "restaurant"
        verbose_name_plural = "restaurants"

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if not self.pk or not self.capacity:
            return

        over_capacity = self.slots.annotate(
            occupied=models.Sum(
                "reservations__party_size",
                filter=models.Q(
                    reservations__status__in=["pending", "accepted"],
                ),
            ),
        ).filter(occupied__gt=self.capacity)
        if over_capacity.exists():
            raise ValidationError(
                {
                    "capacity": (
                        "La capacité ne peut pas être inférieure aux places "
                        "déjà occupées sur un créneau."
                    ),
                },
            )


class Slot(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.PROTECT,
        related_name="slots",
        verbose_name="restaurant",
    )
    date = models.DateField("date")
    start_time = models.TimeField("heure de début")
    end_time = models.TimeField("heure de fin")
    active = models.BooleanField("actif", default=True)

    class Meta:
        ordering = ["date", "start_time"]
        verbose_name = "créneau"
        verbose_name_plural = "créneaux"
        constraints = [
            models.UniqueConstraint(
                fields=["restaurant", "date", "start_time", "end_time"],
                name="unique_exact_slot",
            ),
        ]

    def __str__(self):
        return f"{self.date:%d/%m/%Y} · {self.start_time:%H:%M}–{self.end_time:%H:%M}"

    @property
    def start_at(self):
        value = datetime.combine(self.date, self.start_time)
        return timezone.make_aware(value, timezone.get_current_timezone())

    @property
    def end_at(self):
        value = datetime.combine(self.date, self.end_time)
        return timezone.make_aware(value, timezone.get_current_timezone())

    def clean(self):
        super().clean()
        if not all([self.restaurant_id, self.date, self.start_time, self.end_time]):
            return

        errors = {}
        if self.end_time <= self.start_time:
            errors["end_time"] = "L’heure de fin doit être après l’heure de début."
        else:
            duration = datetime.combine(self.date, self.end_time) - datetime.combine(
                self.date,
                self.start_time,
            )
            if duration > timedelta(hours=3):
                errors["end_time"] = "Un créneau ne peut pas dépasser trois heures."

        overlapping = Slot.objects.filter(
            restaurant=self.restaurant,
            date=self.date,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        ).exclude(pk=self.pk)
        if overlapping.exists():
            errors["start_time"] = "Ce créneau chevauche un créneau existant."

        if errors:
            raise ValidationError(errors)

    def is_bookable(self, now=None):
        now = now or timezone.now()
        last_day = timezone.localdate(now) + timedelta(days=14)
        return (
            self.active
            and self.restaurant.active
            and timezone.localdate(now) <= self.date <= last_day
            and self.start_at >= now + timedelta(hours=3)
        )

    @property
    def remaining_places(self):
        occupied = self.reservations.filter(
            status__in=[Reservation.Status.PENDING, Reservation.Status.ACCEPTED],
        ).aggregate(total=models.Sum("party_size"))["total"] or 0
        return max(0, self.restaurant.capacity - occupied)


def generate_reference():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    token = "".join(secrets.choice(alphabet) for _ in range(16))
    return f"RZV-{token}"


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACCEPTED = "accepted", "Acceptée"
        REFUSED = "refused", "Refusée"
        CANCELLED = "cancelled", "Annulée"

    slot = models.ForeignKey(
        Slot,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="créneau",
    )
    first_name = models.CharField("prénom", max_length=80)
    last_name = models.CharField("nom", max_length=80)
    email = models.EmailField("courriel")
    phone = models.CharField("téléphone", max_length=30)
    party_size = models.PositiveIntegerField(
        "nombre de personnes",
        validators=[MinValueValidator(1)],
    )
    status = models.CharField(
        "statut",
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
    )
    reference = models.CharField(
        "référence",
        max_length=20,
        unique=True,
        default=generate_reference,
        editable=False,
    )
    created_at = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        ordering = ["slot__date", "slot__start_time", "created_at"]
        verbose_name = "réservation"
        verbose_name_plural = "réservations"

    def __str__(self):
        return f"{self.reference} · {self.first_name} {self.last_name}"

    def clean(self):
        super().clean()
        if not self.slot_id or not self.party_size:
            return

        errors = {}
        if not self.slot.is_bookable():
            errors["slot"] = "Ce créneau n’est plus réservable."

        occupied = self.slot.reservations.filter(
            status__in=[self.Status.PENDING, self.Status.ACCEPTED],
        ).exclude(pk=self.pk).aggregate(total=models.Sum("party_size"))["total"] or 0
        if occupied + self.party_size > self.slot.restaurant.capacity:
            errors["party_size"] = "Il ne reste pas assez de places pour ce groupe."

        if errors:
            raise ValidationError(errors)

    def can_cancel(self, now=None):
        now = now or timezone.now()
        return (
            self.status in [self.Status.PENDING, self.Status.ACCEPTED]
            and self.slot.start_at >= now + timedelta(hours=24)
        )

    def accept(self):
        if self.status != self.Status.PENDING:
            raise ValidationError("Seule une demande en attente peut être acceptée.")
        self.status = self.Status.ACCEPTED
        if self.pk:
            self.save(update_fields=["status"])

    def refuse(self):
        if self.status != self.Status.PENDING:
            raise ValidationError("Seule une demande en attente peut être refusée.")
        self.status = self.Status.REFUSED
        if self.pk:
            self.save(update_fields=["status"])

    def cancel(self, now=None):
        if not self.can_cancel(now=now):
            raise ValidationError("Cette réservation ne peut plus être annulée en ligne.")
        self.status = self.Status.CANCELLED
        if self.pk:
            self.save(update_fields=["status"])
