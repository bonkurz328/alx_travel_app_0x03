from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Booking
from .serializers import BookingSerializer
from .tasks import send_booking_confirmation_email

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer

    def perform_create(self, serializer):
        booking = serializer.save(user=self.request.user)
        
        # Send confirmation email asynchronously
        send_booking_confirmation_email.delay(
            booking.id,
            self.request.user.email,
            self.request.user.username,
            booking.listing.title,
            str(booking.check_in_date),
            str(booking.check_out_date),
            str(booking.total_price)
        )
        
    # Optional: Add an endpoint to resend confirmation email
    @action(detail=True, methods=['post'])
    def resend_confirmation(self, request, pk=None):
        booking = self.get_object()
        send_booking_confirmation_email.delay(booking.id)
        return Response({'status': 'Confirmation email sent'})
