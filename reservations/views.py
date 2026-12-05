from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .forms import ReferenceLookupForm, ReservationForm
from .models import Reservation, Restaurant, Slot


def home(request):
    restaurant = Restaurant.objects.filter(active=True).first()
    today = timezone.localdate()
    max_date = today + timedelta(days=14)
    selected_date = parse_date(request.GET.get("date", "")) or today
    date_allowed = today <= selected_date <= max_date
    slots = []
    if restaurant and date_allowed:
        slots = list(
            restaurant.slots.filter(date=selected_date, active=True).order_by("start_time")
        )

    return render(
        request,
        "reservations/home.html",
        {
            "restaurant": restaurant,
            "slots": slots,
            "selected_date": selected_date,
            "date_allowed": date_allowed,
            "min_date": today,
            "max_date": max_date,
        },
    )


@transaction.atomic
def book(request, slot_id):
    slot = get_object_or_404(
        Slot.objects.select_for_update().select_related("restaurant"),
        pk=slot_id,
        active=True,
        restaurant__active=True,
    )
    if not slot.is_bookable():
        raise Http404("Ce créneau n’est plus réservable.")

    reservation = Reservation(slot=slot)
    form = ReservationForm(request.POST or None, instance=reservation)
    if request.method == "POST" and form.is_valid():
        reservation = form.save()
        return redirect("reservations:reservation_detail", reference=reservation.reference)

    return render(
        request,
        "reservations/book.html",
        {"form": form, "slot": slot},
    )


def reservation_detail(request, reference):
    reservation = get_object_or_404(
        Reservation.objects.select_related("slot", "slot__restaurant"),
        reference=reference.upper(),
    )
    return render(
        request,
        "reservations/reservation_detail.html",
        {"reservation": reservation},
    )


def tracking(request):
    form = ReferenceLookupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        reference = form.cleaned_data["reference"]
        if Reservation.objects.filter(reference=reference).exists():
            return redirect(
                "reservations:reservation_detail",
                reference=reference,
            )
        form.add_error("reference", "Référence introuvable.")
    return render(
        request,
        "reservations/tracking.html",
        {"form": form},
    )


@require_POST
def cancel_reservation(request, reference):
    with transaction.atomic():
        reservation = get_object_or_404(
            Reservation.objects.select_for_update().select_related("slot"),
            reference=reference.upper(),
        )
        try:
            reservation.cancel()
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.success(request, "La réservation a bien été annulée.")
    return redirect(
        "reservations:reservation_detail",
        reference=reservation.reference,
    )


def owned_restaurant(user):
    return get_object_or_404(Restaurant, owner=user, active=True)


@login_required
def dashboard(request):
    restaurant = owned_restaurant(request.user)
    reservations = Reservation.objects.filter(
        slot__restaurant=restaurant,
    ).select_related("slot")
    return render(
        request,
        "reservations/dashboard.html",
        {
            "restaurant": restaurant,
            "reservations": reservations,
            "pending_count": reservations.filter(
                status=Reservation.Status.PENDING,
            ).count(),
            "accepted_count": reservations.filter(
                status=Reservation.Status.ACCEPTED,
            ).count(),
        },
    )


@login_required
def manager_reservation_detail(request, reservation_id):
    restaurant = owned_restaurant(request.user)
    reservation = get_object_or_404(
        Reservation.objects.select_related("slot"),
        pk=reservation_id,
        slot__restaurant=restaurant,
    )
    return render(
        request,
        "reservations/manager_reservation_detail.html",
        {"reservation": reservation},
    )


def update_reservation_status(request, reservation_id, action):
    restaurant = owned_restaurant(request.user)
    with transaction.atomic():
        reservation = get_object_or_404(
            Reservation.objects.select_for_update().select_related("slot"),
            pk=reservation_id,
            slot__restaurant=restaurant,
        )
        try:
            action(reservation)
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.success(request, "La demande a bien été mise à jour.")
    return redirect(
        "reservations:manager_reservation_detail",
        reservation_id=reservation.pk,
    )


@login_required
@require_POST
def accept_reservation(request, reservation_id):
    return update_reservation_status(
        request,
        reservation_id,
        lambda reservation: reservation.accept(),
    )


@login_required
@require_POST
def refuse_reservation(request, reservation_id):
    return update_reservation_status(
        request,
        reservation_id,
        lambda reservation: reservation.refuse(),
    )
