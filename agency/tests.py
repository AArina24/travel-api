from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Booking, Destination, Tour


class AgencyAPITests(APITestCase):
    def setUp(self):
        users = get_user_model().objects
        self.staff = users.create_user(username="agent", password="test-password", is_staff=True)
        self.customer = users.create_user(username="customer", password="test-password")
        self.destination = Destination.objects.create(country="Италия", city="Рим")
        self.tour = Tour.objects.create(
            destination=self.destination, title="Рим", start_date="2030-06-01",
            end_date="2030-06-07", price="499.00",
        )

    def authenticate(self, user):
        response = self.client.post(
            "/api/token/", {"username": user.username, "password": "test-password"}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response.data["refresh"]

    def test_jwt_pagination_and_swagger(self):
        for resource in ("destinations", "tours", "bookings"):
            self.assertEqual(self.client.get(f"/api/{resource}/").status_code, 401)
        self.assertContains(self.client.get("/api/docs/"), "SwaggerUIBundle")
        schema = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json").json()
        self.assertEqual(schema["components"]["securitySchemes"]["jwtAuth"]["scheme"], "bearer")

        refresh = self.authenticate(self.customer)
        self.assertIn("access", self.client.post(
            "/api/token/refresh/", {"refresh": refresh}, format="json",
        ).data)
        Destination.objects.bulk_create([
            Destination(country="Испания", city=f"Город {i}") for i in range(10)
        ])
        for resource in ("destinations", "tours", "bookings"):
            result = self.client.get(f"/api/{resource}/")
            self.assertEqual(result.status_code, 200)
            self.assertEqual(set(result.data), {"count", "next", "previous", "results"})
        self.assertEqual(len(self.client.get("/api/destinations/").data["results"]), 10)
        self.assertEqual(len(self.client.get("/api/destinations/?page=2").data["results"]), 1)

    def test_catalog_crud_and_protection(self):
        self.authenticate(self.staff)
        destination = self.client.post("/api/destinations/", {"country": "Франция", "city": "Париж"})
        self.assertEqual(destination.status_code, 201)
        destination_url = f"/api/destinations/{destination.data['id']}/"
        self.assertEqual(self.client.get(destination_url).status_code, 200)
        self.assertEqual(self.client.patch(destination_url, {"city": "Ницца"}).status_code, 200)
        tour = self.client.post("/api/tours/", {
            "destination": destination.data["id"], "title": "Ницца",
            "start_date": "2030-07-01", "end_date": "2030-07-07", "price": "600.00",
        })
        self.assertEqual(tour.status_code, 201)
        tour_url = f"/api/tours/{tour.data['id']}/"
        self.assertEqual(self.client.get(tour_url).status_code, 200)
        self.assertEqual(self.client.patch(tour_url, {"end_date": "2030-06-30"}).status_code, 400)
        self.assertEqual(self.client.patch(tour_url, {"price": "550.50"}).status_code, 200)
        self.assertEqual(self.client.delete(destination_url).status_code, 409)
        self.assertEqual(self.client.delete(tour_url).status_code, 204)
        self.assertEqual(self.client.delete(destination_url).status_code, 204)

    def test_booking_crud_and_owner_scope(self):
        other = Booking.objects.create(tour=self.tour, customer=self.staff, travelers=1)
        self.authenticate(self.customer)
        self.assertEqual(self.client.post("/api/destinations/", {}).status_code, 403)
        self.assertEqual(self.client.get(f"/api/bookings/{other.id}/").status_code, 404)
        booking = self.client.post("/api/bookings/", {
            "tour": self.tour.id, "travelers": 2, "customer": self.staff.id,
        })
        self.assertEqual(booking.status_code, 201)
        self.assertEqual(booking.data["customer"], self.customer.id)
        url = f"/api/bookings/{booking.data['id']}/"
        self.assertEqual(self.client.get("/api/bookings/").data["count"], 1)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {"travelers": 3}).data["travelers"], 3)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
