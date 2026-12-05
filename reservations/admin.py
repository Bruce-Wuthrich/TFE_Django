from django.contrib import admin

from .models import Reservation, Restaurant, Slot


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "capacity", "active", "owner")
    list_filter = ("active",)
    search_fields = ("name", "address", "email")


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ("restaurant", "date", "start_time", "end_time", "active")
    list_filter = ("active", "date")
    search_fields = ("restaurant__name",)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "last_name",
        "first_name",
        "slot",
        "party_size",
        "status",
    )
    list_filter = ("status", "slot__date")
    search_fields = ("reference", "last_name", "first_name", "email", "phone")
    readonly_fields = ("reference", "created_at")
