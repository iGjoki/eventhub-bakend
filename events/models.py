from django.db.models import Count, F, Q
from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

class EventQuerySet(models.QuerySet):
    def active_with_details(self):
        """Fixes N+1: one JOIN query for category and organizer,
        plus one batch query for attendees."""
        return (self.filter(is_active=True)
                .select_related('category', 'organizer')
                .prefetch_related('attendees'))

    def cheap_or_web_dev(self):
        """Q object: price < 50 OR category slug is 'web-dev'."""
        return self.filter(Q(price__lt=50) | Q(category__slug='web-dev'))

    def over_capacity(self):
        """F expression: attendee count greater than max_capacity."""
        return (self.annotate(attendee_count=Count('attendees'))
                .filter(attendee_count__gt=F('max_capacity')))
    
class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    max_capacity = models.PositiveIntegerField()
    event_date = models.DateField()
    is_active = models.BooleanField(default=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='events')
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='organized_events')
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='attending_events', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    objects = EventQuerySet.as_manager()

    def __str__(self):
        return self.title