from django.conf import settings
from django.db import models


class Destination(models.Model):
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["country", "city"], name="unique_destination"),
        ]


class Tour(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT, related_name="tours")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=models.Q(price__gt=0), name="positive_tour_price"),
            models.CheckConstraint(
                condition=models.Q(end_date__gte=models.F("start_date")), name="valid_tour_dates",
            ),
        ]


class Booking(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.PROTECT, related_name="bookings")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    travelers = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=models.Q(travelers__gte=1), name="positive_travelers"),
        ]
