from rest_framework import generics
from .models import Event
from .serializers import EventSerializer


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer

    def get_queryset(self):
        queryset = (Event.objects.select_related('category', 'organizer')
                    .prefetch_related('attendees'))
        category = self.request.query_params.get('category')
        max_price = self.request.query_params.get('max_price')
        search = self.request.query_params.get('search')
        if category:
            queryset = queryset.filter(category__slug=category)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = (Event.objects.select_related('category', 'organizer')
                .prefetch_related('attendees'))
    serializer_class = EventSerializer
    