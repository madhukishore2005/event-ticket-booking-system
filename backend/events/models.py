
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator


class Event(models.Model):
    event_code = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=200)

    venue = models.CharField(max_length=255)

    category = models.CharField(max_length=100)

    event_date = models.DateTimeField()

    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    total_seats = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    available_seats = models.PositiveIntegerField(
        validators=[MinValueValidator(0)]
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_events'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        errors = {}

        if self.total_seats is not None and self.total_seats < 1:
            errors['total_seats'] = 'Total seats must be at least 1.'

        if (
            self.available_seats is not None
            and self.total_seats is not None
            and self.available_seats > self.total_seats
        ):
            errors['available_seats'] = (
                'Available seats cannot exceed total seats.'
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f'{self.event_code} - {self.name}'
