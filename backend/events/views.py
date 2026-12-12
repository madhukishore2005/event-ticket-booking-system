
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser

from .models import Event
from .serializers import EventSerializer


class EventListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]

    def get(self, request):
        events = Event.objects.filter(
            event_date__gt=timezone.now()
        ).order_by('event_date')

        serializer = EventSerializer(events, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = EventSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class EventSearchView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        params = request.query_params
        events = Event.objects.filter(
            event_date__gt=timezone.now()
        )

        search_query = params.get('search', '').strip()

        if search_query:
            events = events.filter(
                Q(name__icontains=search_query) |
                Q(category__icontains=search_query) |
                Q(venue__icontains=search_query) |
                Q(event_code__icontains=search_query)
            )

        start_date = params.get('start_date')
        end_date = params.get('end_date')
        min_price = params.get('min_price')
        max_price = params.get('max_price')

        if start_date:
            parsed_start = parse_date(start_date)
            if not parsed_start:
                return Response(
                    {'error': 'Invalid start_date. Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            events = events.filter(event_date__date__gte=parsed_start)

        if end_date:
            parsed_end = parse_date(end_date)
            if not parsed_end:
                return Response(
                    {'error': 'Invalid end_date. Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            events = events.filter(event_date__date__lte=parsed_end)

        try:
            if min_price is not None:
                events = events.filter(
                    ticket_price__gte=Decimal(min_price)
                )

            if max_price is not None:
                events = events.filter(
                    ticket_price__lte=Decimal(max_price)
                )
        except (InvalidOperation, ValueError):
            return Response(
                {'error': 'Invalid price. Provide a valid number.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if (
            min_price is not None
            and max_price is not None
            and Decimal(min_price) > Decimal(max_price)
        ):
            return Response(
                {'error': 'min_price cannot exceed max_price.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        events = events.order_by('event_date')
        serializer = EventSerializer(events, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class EventDetailView(APIView):
    permission_classes = [IsAdminUser]

    def put(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        serializer = EventSerializer(event, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        event = get_object_or_404(Event, pk=pk)

        try:
            event.delete()
        except ProtectedError:
            return Response(
                {
                    'error': (
                        'Cannot delete this event because existing '
                        'bookings are associated with it.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(status=status.HTTP_204_NO_CONTENT)
