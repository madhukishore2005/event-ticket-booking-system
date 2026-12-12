
from django.contrib import admin
from django.urls import path, include

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication endpoints
    path('api/auth/', include('accounts.urls')),

    # Backward-compatible account endpoints
    path('api/accounts/', include('accounts.urls')),

    # Event endpoints
    path('api/events/', include('events.urls')),

    # Booking endpoints
    path('api/', include('bookings.urls')),

    # API documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),
]
