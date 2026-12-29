from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils import timezone
from movies.models import Movie
from cinemas.models import CinemaHall, Seat
from django.db.models import Q

class Showtime(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.PROTECT,
        related_name='showtimes'
    )

    hall = models.ForeignKey(
        CinemaHall,
        on_delete=models.PROTECT,
        related_name='showtimes'
    )

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    ticket_price = models.PositiveIntegerField()

    def clean(self):
        if self.end_time <= self.start_time:
          raise ValidationError("End time must be after start time.")
        overlapping_showtimes = Showtime.objects.filter(
            hall=self.hall,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time
        ).exclude(pk=self.pk)

        if overlapping_showtimes.exists():
            raise ValidationError(
                "This hall already has a showtime during this period."
            )
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.movie.title} - {self.start_time}"
    
class Reservation(models.Model):
     STATUS_CHOICES = [
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]

     user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reservations'
    )

     showtime = models.ForeignKey(
        Showtime,
        on_delete=models.PROTECT,
        related_name='reservations'
    )

     created_at = models.DateTimeField(default=timezone.now)

     status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='CONFIRMED'
    )

     def __str__(self):
        return f"{self.user} - {self.showtime}"
    
class ReservationSeat(models.Model):

    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name='reserved_seats'
    )

    seat = models.ForeignKey(
        Seat,
        on_delete=models.PROTECT,
        related_name='reservations'
    )
    
    showtime = models.ForeignKey(
         Showtime,
        on_delete=models.PROTECT,
        related_name='reserved_seats'
)
   
    price_at_booking = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    def clean(self):
        if self.reservation.showtime != self.showtime:
            raise ValidationError(
                "Reservation and seat must belong to the same showtime."
            )
        if self.seat.hall != self.showtime.hall:
            raise ValidationError(
               "Seat must belong to the same hall as the showtime."
    )
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    
    class Meta:
        constraints = [
             models.UniqueConstraint(
                fields=['showtime', 'seat'],
                 condition=Q(is_active=True),
                 name='unique_active_seat_per_showtime'
        )
    ]

