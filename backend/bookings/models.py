
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

from events.models import Event


class Booking(models.Model):

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    tickets = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    price_at_booking = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    booked_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed'
    )

    def __str__(self):
        return (
            f'Booking #{self.id} - '
            f'{self.user.username} - {self.event.name}'
        )
