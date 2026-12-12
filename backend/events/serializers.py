
from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Event
        fields = [
            'id',
            'event_code',
            'name',
            'venue',
            'category',
            'event_date',
            'ticket_price',
            'total_seats',
            'available_seats',
            'created_by',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'created_by',
            'created_at',
            'updated_at'
        ]

    def validate(self, attrs):
        total_seats = attrs.get(
            'total_seats',
            getattr(self.instance, 'total_seats', None)
        )

        available_seats = attrs.get(
            'available_seats',
            getattr(self.instance, 'available_seats', None)
        )

        if (
            total_seats is not None
            and available_seats is not None
            and available_seats > total_seats
        ):
            raise serializers.ValidationError({
                'available_seats':
                    'Available seats cannot exceed total seats.'
            })

        return attrs
