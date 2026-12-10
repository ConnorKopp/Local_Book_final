from django.urls import path

from .views import (
    VenueCreateView,
    VenueDetailView,
    VenueListView,
    VenueUpdateView,
    VenueDeleteView,
    book_venue,
    manage_availability,
    update_booking_status,
    venue_feed,
    venue_feed_items,
    my_venues,
    delete_venue_image,
    event_feed,
    event_feed_items
)

urlpatterns = [
    path("", VenueListView.as_view(), name="venue_list"),
    path("feed/", venue_feed, name="venue_feed"),
    path("feed/items/", venue_feed_items, name="venue_feed_items"),
    path("new/", VenueCreateView.as_view(), name="venue_create"),
    path("<int:pk>/", VenueDetailView.as_view(), name="venue_detail"),
    path("<int:pk>/edit/", VenueUpdateView.as_view(), name="venue_edit"),
    path("<int:pk>/availability/", manage_availability, name="venue_availability"),
    path("<int:pk>/book/", book_venue, name="venue_book"),
    path(
        "<int:pk>/bookings/<int:booking_pk>/status/",
        update_booking_status,
        name="booking_update_status",
    ),
    path("my_venues/", my_venues, name="my_venues"),
    path(
        "<int:pk>/images/<int:image_pk>/delete/",
        delete_venue_image,
        name="delete_venue_image",
    ),
    path("<int:pk>/delete/", VenueDeleteView.as_view(), name="venue_delete"),
    path("events/", event_feed, name="event_feed"),
    path("events/items/", event_feed_items, name="event_feed_items"),
]