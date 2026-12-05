from datetime import timedelta

from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from .forms import ReservationForm
from .models import Reservation, Restaurant, Slot


def home(request):
    restaurant = Restaurant.objects.filter(active=True).first()
    selected_date = parse_date(request.GET.get("date", "")) or timezone.localdate()
    slots = []
    if restaurant:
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
            "min_date": timezone.localdate(),
            "max_date": timezone.localdate() + timedelta(days=14),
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
        reference=reference,
    )
    return render(
        request,
        "reservations/reservation_detail.html",
        {"reservation": reservation},
    )
