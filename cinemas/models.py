from django.db import models

from django.db import models


class CinemaHall(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.name
    
class Seat(models.Model):
    hall = models.ForeignKey(
        CinemaHall,
        on_delete=models.CASCADE,
        related_name='seats'
    )
    row = models.CharField(max_length=5)
    number = models.PositiveIntegerField()
    class Meta:
     constraints = [
        models.UniqueConstraint(
            fields=['hall', 'row', 'number'],
            name='unique_seat_per_hall'
        )
    ]

    def __str__(self):
        return f"{self.row}{self.number}"