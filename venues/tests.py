from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import AvailableDate, Booking, Venue


class VenueEditingTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            username="owner",
            password="test-password",
        )
        self.other_user = user_model.objects.create_user(
            username="other",
            password="test-password",
        )
        self.venue = Venue.objects.create(
            owner=self.owner,
            name="Community Hall",
            description="Original description",
            address="123 Main Street",
            city="Springfield",
            capacity=50,
            price_per_hour=25,
        )

    def test_owner_can_edit_venue_description(self):
        self.client.login(username="owner", password="test-password")

        response = self.client.post(
            reverse("venue_edit", args=[self.venue.pk]),
            {
                "name": "Community Hall",
                "description": "Updated description",
                "address": "123 Main Street",
                "city": "Springfield",
                "capacity": 60,
                "price_per_hour": 30,
            },
        )

        self.assertRedirects(
            response,
            reverse("venue_detail", args=[self.venue.pk]),
        )
        self.venue.refresh_from_db()
        self.assertEqual(self.venue.description, "Updated description")

    def test_non_owner_cannot_edit_venue(self):
        self.client.login(username="other", password="test-password")

        response = self.client.get(
            reverse("venue_edit", args=[self.venue.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_my_venues_requires_login(self):
        response = self.client.get(reverse("my_venues"))

        self.assertEqual(response.status_code, 302)

    def test_owner_can_open_availability_page(self):
        self.client.login(username="owner", password="test-password")

        response = self.client.get(
            reverse("venue_availability", args=[self.venue.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manage availability for Community Hall")

    def test_owner_can_save_available_dates(self):
        self.client.login(username="owner", password="test-password")
        available_date = timezone.localdate() + timedelta(days=10)

        response = self.client.post(
            reverse("venue_availability", args=[self.venue.pk]),
            {"dates": available_date.isoformat()},
        )

        self.assertRedirects(
            response,
            reverse("venue_detail", args=[self.venue.pk]),
        )
        self.assertTrue(
            self.venue.available_dates.filter(date=available_date).exists()
        )

    def test_booking_submission_creates_pending_request_for_owner_decision(self):
        requested_date = timezone.localdate() + timedelta(days=12)
        AvailableDate.objects.create(venue=self.venue, date=requested_date)
        self.client.login(username="other", password="test-password")

        response = self.client.post(
            reverse("venue_book", args=[self.venue.pk]),
            {"event_name": "Birthday", "dates": requested_date.isoformat()},
        )

        self.assertRedirects(
            response,
            reverse("venue_detail", args=[self.venue.pk]),
        )
        booking = Booking.objects.get(venue=self.venue, date=requested_date)
        self.assertEqual(booking.status, Booking.Status_PENDING)

        self.client.login(username="owner", password="test-password")
        response = self.client.get(reverse("venue_detail", args=[self.venue.pk]))
        self.assertContains(response, "Accept request")
        self.assertContains(response, "Decline request")

    def test_owner_can_decline_request_and_make_date_available_again(self):
        requested_date = timezone.localdate() + timedelta(days=14)
        booking = Booking.objects.create(
            venue=self.venue,
            booker=self.other_user,
            date=requested_date,
            event_name="Birthday",
        )
        self.client.login(username="owner", password="test-password")

        response = self.client.post(
            reverse(
                "booking_update_status",
                args=[self.venue.pk, booking.pk],
            ),
            {"status": Booking.Status_Declined},
        )

        self.assertRedirects(
            response,
            reverse("venue_detail", args=[self.venue.pk]),
        )
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status_Declined)

        AvailableDate.objects.create(venue=self.venue, date=requested_date)
        self.client.login(username="other", password="test-password")
        response = self.client.get(reverse("venue_detail", args=[self.venue.pk]))
        self.assertIn(requested_date.isoformat(), response.context["bookable_dates"])

    def test_non_owner_cannot_decide_booking_request(self):
        booking = Booking.objects.create(
            venue=self.venue,
            booker=self.other_user,
            date=timezone.localdate() + timedelta(days=16),
            event_name="Birthday",
        )
        self.client.login(username="other", password="test-password")

        response = self.client.post(
            reverse(
                "booking_update_status",
                args=[self.venue.pk, booking.pk],
            ),
            {"status": Booking.Status_Declined},
        )

        self.assertEqual(response.status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status_PENDING)
