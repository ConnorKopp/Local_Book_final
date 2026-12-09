from django.db import models
from django.conf import settings
from django.urls import reverse


class Venue(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="venues"
    )
    name = models.CharField(max_length=120)
    description = models.TextField()
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()
    price_per_hour = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        help_text="Leave blank if the space is free to use.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    

    def get_absolute_url(self):
        return reverse("venue_detail", args=[self.pk])

class AvailableDate(models.Model):
    venue = models.ForeignKey(
        Venue, on_delete=models.CASCADE, related_name="available_dates"
    )
    date = models.DateField()



    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(fields=["venue", "date"], name="unique_available_date")
        ]

    def __str__(self):
        return f"{self.venue.name} on {self.date}"


class Booking(models.Model):
    Status_PENDING = "pending"
    Status_CONFIRMED = "confirmed"
    Status_Declined = "declined"
    Status_CHOICES = [
        (Status_PENDING, "Pending"),
        (Status_CONFIRMED, "Confirmed"),
        (Status_Declined, "Declined"),
    ]
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="bookings")
    booker = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings"
    )

    status = models.CharField(
        max_length=20,
        choices=Status_CHOICES,
        default=Status_PENDING
    )
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    date = models.DateField()
    event_name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)
            
    is_private = models.BooleanField(default=False)

    class Meta:
        ordering = ["date", "start_time"]
        

    def __str__(self):
        return f"{self.event_name} at {self.venue.name} on {self.date}"


class VenueImage(models.Model):
    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name="images"
    )
    image = models.ImageField(upload_to="venue_images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]

    def __str__(self):
        return f"Image for {self.venue.name}"