from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.response import Response

from .models import Booking, Destination, Tour
from .serializers import BookingSerializer, DestinationSerializer, TourSerializer


class CatalogPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in SAFE_METHODS or request.user.is_staff
        )


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = (CatalogPermission,)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Запись используется в связанных данных."},
                status=status.HTTP_409_CONFLICT,
            )


class DestinationViewSet(CatalogViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer


class TourViewSet(CatalogViewSet):
    queryset = Tour.objects.all()
    serializer_class = TourSerializer


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.queryset.none()
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(customer=user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)
