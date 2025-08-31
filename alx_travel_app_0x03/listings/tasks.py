from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Booking

@shared_task
def send_booking_confirmation_email(booking_id):
    """
    Send booking confirmation email asynchronously
    """
    try:
        booking = Booking.objects.get(id=booking_id)
        user = booking.user
        listing = booking.listing
        
        subject = f'Booking Confirmation - {listing.title}'
        
        # Simple email content (can be enhanced with HTML templates later)
        message = f"""
        Hello {user.username},
        
        Your booking has been confirmed! 🎉
        
        Booking Details:
        - Property: {listing.title}
        - Check-in: {booking.check_in_date}
        - Check-out: {booking.check_out_date}
        - Guests: {booking.guests}
        - Total Price: ${booking.total_price}
        
        Address: {listing.address}
        
        We're looking forward to hosting you! If you have any questions, 
        please don't hesitate to contact us.
        
        Best regards,
        The ALX Travel Team
        """
        
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        return f"Email sent successfully to {user.email}"
    
    except Booking.DoesNotExist:
        return "Booking not found"
    except Exception as e:
        return f"Error sending email: {str(e)}"
