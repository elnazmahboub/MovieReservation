from django.db import transaction
from django.core.exceptions import PermissionDenied
from django.http import Http404
from .models import Reservation
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404

from cinemas.models import Seat
from .models import Showtime, Reservation, ReservationSeat


@transaction.atomic
def cancel_reservation(reservation_id, user):

    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        raise Http404("Reservation not found.")

    if reservation.user != user:
        raise PermissionDenied(
            "You cannot cancel this reservation."
        )

    if reservation.status == 'CANCELLED':
        return

    reservation.status = 'CANCELLED'
    reservation.save()

    reservation.reserved_seats.update(is_active=False)

@transaction.atomic
def book_seat(user, showtime_id, seat_id):

    seat = Seat.objects.select_for_update().get(id=seat_id)

    showtime = get_object_or_404(Showtime, id=showtime_id)

    if seat.hall != showtime.hall:
        raise ValidationError("Invalid seat for this showtime.")
    