from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Order, Payment
from django.utils import timezone

class VerifyDeliveryCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        code = request.data.get('delivery_code')
        try:
            order = Order.objects.get(id=order_id)
            if order.status != 'Out for Delivery':
                return Response({'error': 'Order is not out for delivery.'}, status=400)
            if order.delivery_code != code:
                return Response({'error': 'Invalid delivery code.'}, status=400)
            # Mark as delivered
            order.status = 'Delivered'
            order.delivered_at = timezone.now()
            order.save()
            # Process payment
            payment, created = Payment.objects.get_or_create(order=order)
            payment.amount = order.total_price
            payment.payment_status = 'Completed'
            payment.paid_at = timezone.now()
            payment.save()
            return Response({'message': 'Delivery code verified. Order delivered and payment processed.'})
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)
