from decimal import Decimal

from rest_framework import serializers

from .models import Booking, Destination, Tour


class DestinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Destination
        fields = ("id", "country", "city")


class TourSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tour
        fields = ("id", "destination", "title", "description", "start_date", "end_date", "price")
        extra_kwargs = {"price": {"min_value": Decimal("0.01")}}

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError({"end_date": "Укажите дату не раньше даты начала."})
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ("id", "tour", "customer", "travelers", "created_at")
        read_only_fields = ("customer", "created_at")
        extra_kwargs = {"travelers": {"min_value": 1}}
