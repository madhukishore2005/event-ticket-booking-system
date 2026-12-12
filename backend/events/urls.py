
from django.urls import path

from .views import (
    EventListCreateView,
    EventSearchView,
    EventDetailView,
)

urlpatterns = [
    path('', EventListCreateView.as_view(), name='event-list-create'),
    path('search/', EventSearchView.as_view(), name='event-search'),
    path('<int:pk>/', EventDetailView.as_view(), name='event-detail'),
]
