from rest_framework import serializers
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class EventSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    organizer_email = serializers.ReadOnlyField(source='organizer.email')
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ['id', 'title', 'description', 'price', 'max_capacity',
                  'event_date', 'is_active', 'category', 'category_name',
                  'organizer', 'organizer_email', 'attendee_count', 'created_at']
        read_only_fields = ['id', 'organizer', 'created_at']

    def get_attendee_count(self, obj):
        return len(obj.attendees.all())

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return value