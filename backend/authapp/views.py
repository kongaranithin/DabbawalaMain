from .models import Address
from rest_framework import generics, permissions
from .serializers import AddressSerializer
from django.db import DatabaseError

# Address API: List and Create
class AddressListCreateView(generics.ListCreateAPIView):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        try:
            serializer.save(user=self.request.user)
        except DatabaseError as e:
            # Convert DB errors (missing column, etc.) into a validation error
            # so the API returns 400 instead of 500 and frontend can show a friendly message.
            raise serializers.ValidationError({'detail': 'Database schema issue: please run migrations. ' \
                                                   'Original error: %s' % str(e)})

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from .serializers import UserRegistrationSerializer, NotificationSerializer
from .login_serializers import LoginSerializer
from .otp_serializers import OTPVerifySerializer
from .models import OTP, Notification, Order, DeliveryPartner, MenuItem, Restaurant, Address
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from django.utils import timezone
from django.db.models import Q
from .serializers import OrderSerializer, CreateOrderSerializer
from .serializers import RestaurantSerializer
from rest_framework.permissions import IsAdminUser

class LoginView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'username': user.username,
                'is_staff': user.is_staff,
                'message': f'Welcome, {user.username}!'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class OTPVerifyView(APIView):
    permission_classes = []
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        if serializer.is_valid():
            user = User.objects.get(username=serializer.validated_data['username'])
            otp_obj = OTP.objects.get(user=user)
            otp_obj.is_verified = True
            otp_obj.save()
            return Response({'message': 'OTP verified, user activated!'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class NotificationListView(generics.ListAPIView):
    """List notifications for the authenticated user."""
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-id')


class NotificationMarkReadView(APIView):
    """Mark a single notification as read."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            notif = Notification.objects.get(id=pk, user=request.user)
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found.'}, status=404)
        notif.is_read = True
        notif.save()
        return Response({'message': 'Notification marked as read.'})

class UserRegistrationView(APIView):
    permission_classes = []
    def post(self, request):
           serializer = UserRegistrationSerializer(data=request.data)
           if serializer.is_valid():
               user = serializer.save()
               # Create CustomerProfile automatically
               from .models import CustomerProfile
               if not CustomerProfile.objects.filter(user=user).exists():
                   CustomerProfile.objects.create(user=user, phone=request.data.get('phone', ''))
               return Response({'message': 'User registered successfully!'}, status=status.HTTP_201_CREATED)
           return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
# Order API Views
class OrderListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        return Order.objects.filter(Q(customer__user=user) | Q(delivery_partner__user=user)).order_by('-ordered_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateOrderSerializer
        return OrderSerializer

    def perform_create(self, serializer):
        # If restaurant is provided, validate as food order; else, allow pickup/delivery order
        restaurant = serializer.validated_data.get('restaurant', None)
        items = self.request.data.get('items', [])
        if restaurant:
            if not restaurant.is_active:
                raise serializers.ValidationError('Restaurant is not accepting orders.')
            for item in items:
                menu_item = MenuItem.objects.get(id=item['menu_item'])
                if not menu_item.is_available:
                    raise serializers.ValidationError(f"Menu item {menu_item.name} is not available.")
        # Save order
        order = serializer.save(request=self.request)

        # Try auto-assign nearest available biker (DeliveryPartner) — bikers only
        try:
            # require pickup address coordinates
            pickup = order.pickup_address
            if pickup and pickup.latitude and pickup.longitude:
                # gather available bikers with known locations
                partners = DeliveryPartner.objects.filter(is_available=True, latitude__isnull=False, longitude__isnull=False)
                if partners.exists():
                    # Haversine distance
                    import math

                    def haversine(lat1, lon1, lat2, lon2):
                        R = 6371  # km
                        phi1 = math.radians(float(lat1))
                        phi2 = math.radians(float(lat2))
                        dphi = math.radians(float(lat2) - float(lat1))
                        dlambda = math.radians(float(lon2) - float(lon1))
                        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
                        return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1-a)))

                    nearest = None
                    nearest_dist = None
                    for p in partners:
                        d = haversine(pickup.latitude, pickup.longitude, p.latitude, p.longitude)
                        if nearest is None or d < nearest_dist:
                            nearest = p
                            nearest_dist = d

                    # Assign if within radius (configurable, e.g., 7 km)
                    MAX_KM = 7
                    if nearest and nearest_dist is not None and nearest_dist <= MAX_KM:
                        order.delivery_partner = nearest
                        order.status = 'Accepted'
                        order.save()
                        nearest.is_available = False
                        nearest.save()
                        # Notify partner
                        try:
                            Notification.objects.create(user=nearest.user, message=f'You have been assigned order #{order.id}.')
                        except Exception:
                            pass
                        # Notify customer
                        try:
                            Notification.objects.create(user=order.customer.user, message=f'Biker assigned for your order #{order.id}.')
                        except Exception:
                            pass
                    else:
                        # No immediate nearby partner — create broadcast notifications for available bikers within larger radius
                        BROADCAST_KM = 15
                        for p in partners:
                            try:
                                d = haversine(pickup.latitude, pickup.longitude, p.latitude, p.longitude)
                                if d <= BROADCAST_KM:
                                    Notification.objects.create(user=p.user, message=f'New nearby order #{order.id} available to accept.')
                            except Exception:
                                continue
        except Exception:
            # don't fail order creation if assignment fails
            pass

class AssignDeliveryPartnerView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            if order.delivery_partner is not None:
                return Response({'error': 'Order already assigned.'}, status=400)
            # Find nearest available delivery partner (simple: first available)
            partner = DeliveryPartner.objects.filter(is_available=True).first()
            if not partner:
                return Response({'error': 'No delivery partner available.'}, status=400)
            order.delivery_partner = partner
            order.status = 'Accepted'
            order.save()
            partner.is_available = False
            partner.save()
            return Response({'message': 'Delivery partner assigned.', 'partner_id': partner.id})
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Only allow customer, assigned delivery partner, or staff to view
        user = request.user
        owner_user = order.customer.user if order.customer else None
        delivery_user = order.delivery_partner.user if order.delivery_partner else None
        if owner_user == user or delivery_user == user or user.is_staff:
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)


class AvailableOrdersView(APIView):
    """List unassigned orders available for delivery partners."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Only delivery partners should use this endpoint
        try:
            partner = DeliveryPartner.objects.get(user=request.user)
        except DeliveryPartner.DoesNotExist:
            return Response({'error': 'Not a delivery partner.'}, status=403)

        orders = Order.objects.filter(delivery_partner__isnull=True).filter(status__in=['Pending', 'Ready']).order_by('ordered_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


class AcceptOrderView(APIView):
    """Allow a delivery partner to accept/claim an order."""
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        try:
            partner = DeliveryPartner.objects.get(user=request.user)
        except DeliveryPartner.DoesNotExist:
            return Response({'error': 'Not a delivery partner.'}, status=403)

        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)

        if order.delivery_partner is not None:
            return Response({'error': 'Order already assigned.'}, status=400)

        order.delivery_partner = partner
        order.status = 'Accepted'
        order.save()

        partner.is_available = False
        partner.save()

        return Response({'message': 'Order accepted.', 'order_id': order.id})


class UpdatePartnerLocationView(APIView):
    """Delivery partner posts their current GPS location."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            partner = DeliveryPartner.objects.get(user=request.user)
        except DeliveryPartner.DoesNotExist:
            return Response({'error': 'Not a delivery partner.'}, status=403)

        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        if lat is None or lng is None:
            return Response({'error': 'latitude and longitude required.'}, status=400)

        try:
            partner.latitude = lat
            partner.longitude = lng
            from django.utils import timezone
            partner.last_location_update = timezone.now()
            partner.save()
            # Broadcast location update to any orders assigned to this partner
            try:
                from asgiref.sync import async_to_sync
                from channels.layers import get_channel_layer
                channel_layer = get_channel_layer()
                # Notify all orders assigned to this partner
                orders = Order.objects.filter(delivery_partner=partner)
                payload = {
                    'order_updates': [],
                    'partner': {
                        'id': partner.id,
                        'latitude': float(partner.latitude) if partner.latitude is not None else None,
                        'longitude': float(partner.longitude) if partner.longitude is not None else None,
                        'last_location_update': partner.last_location_update.isoformat() if partner.last_location_update else None,
                    }
                }
                for o in orders:
                    group = f'order_{o.id}'
                    async_to_sync(channel_layer.group_send)(group, {'type': 'order.update', 'data': payload})
            except Exception:
                # Don't block on broadcasting errors
                pass
            return Response({'message': 'Location updated.'})
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class GetOrderTrackingView(APIView):
    """Return current tracking info for an order (delivery partner location if assigned)."""
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)

        data = {
            'order_id': order.id,
            'status': order.status,
            'delivery_code': order.delivery_code,
            'pickup_address': order.pickup_address.id if order.pickup_address else None,
            'drop_address': order.drop_address.id if order.drop_address else None,
        }
        if order.delivery_partner:
            partner = order.delivery_partner
            data['delivery_partner'] = {
                'id': partner.id,
                'latitude': float(partner.latitude) if partner.latitude is not None else None,
                'longitude': float(partner.longitude) if partner.longitude is not None else None,
                'last_location_update': partner.last_location_update,
            }
        else:
            data['delivery_partner'] = None

        return Response(data)

class UpdateOrderStatusView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            status_val = request.data.get('status')
            if status_val not in ['Pending', 'Accepted', 'Picked Up', 'Out for Delivery', 'Delivered', 'Cancelled']:
                return Response({'error': 'Invalid status.'}, status=400)
            order.status = status_val
            if status_val == 'Delivered':
                order.delivered_at = timezone.now()
                if order.delivery_partner:
                    order.delivery_partner.is_available = True
                    order.delivery_partner.save()
            order.save()
            return Response({'message': 'Order status updated.'})
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)


class ProcessPaymentView(APIView):
    """Simple mock payment processing endpoint.
    POST body: { order_id: int, payment_method: 'COD'|'UPI', upi_id?: string }
    This endpoint will mark the related Payment object as 'Completed' for UPI (mock),
    or leave as 'Pending' for COD. Returns payment status and order id.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        payment_method = request.data.get('payment_method', 'COD')
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)

        # Only the owning customer or staff may process payment for the order
        user = request.user
        if not (user.is_staff or (order.customer and order.customer.user == user)):
            return Response({'error': 'Permission denied.'}, status=403)

        # Ensure a Payment object exists
        payment = None
        try:
            payment = order.payment
        except Exception:
            from .models import Payment
            payment = Payment.objects.create(order=order, amount=order.total_price, payment_method=payment_method, payment_status='Pending')

        # Mock UPI: accept immediately and mark paid
        if payment_method and payment_method.upper() == 'UPI':
            payment.payment_status = 'Completed'
            from django.utils import timezone
            payment.paid_at = timezone.now()
            payment.save()
            return Response({'order_id': order.id, 'payment_status': payment.payment_status})

        # COD: leave as pending
        payment.payment_status = 'Pending'
        payment.payment_method = payment_method
        payment.save()
        return Response({'order_id': order.id, 'payment_status': payment.payment_status})


class CreateRazorpayOrderView(APIView):
    """Create a Razorpay order and return necessary info to the frontend."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Expect body: { order_id: int }
        order_id = request.data.get('order_id')
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=404)

        # Only the owning customer may create payment
        if not (request.user.is_staff or (order.customer and order.customer.user == request.user)):
            return Response({'error': 'Permission denied.'}, status=403)

        from django.conf import settings
        # If Razorpay keys or SDK are missing, return a mock razorpay_order for local testing
        amount_paise = int(float(order.total_price) * 100)
        rp_order = None
        key_id = getattr(settings, 'RAZORPAY_KEY_ID', '')
        key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '')
        try:
            if key_id and key_secret:
                import razorpay
                client = razorpay.Client(auth=(key_id, key_secret))
                data = {
                    'amount': amount_paise,
                    'currency': 'INR',
                    'receipt': f'order_{order.id}',
                    'payment_capture': 1,
                }
                try:
                    rp_order = client.order.create(data=data)
                except Exception as e:
                    return Response({'error': str(e)}, status=500)
            else:
                # Mock order (useful for local/dev without Razorpay)
                rp_order = {
                    'id': f'mock_order_{order.id}',
                    'amount': amount_paise,
                    'currency': 'INR',
                }
                key_id = key_id or 'MOCK_KEY'
        except Exception:
            # If SDK import fails but keys present or not, fall back to mock
            rp_order = {'id': f'mock_order_{order.id}', 'amount': amount_paise, 'currency': 'INR'}
            key_id = key_id or 'MOCK_KEY'

        # Save razorpay order id on our Payment object for correlation
        try:
            payment = order.payment
        except Exception:
            from .models import Payment
            payment = Payment.objects.create(order=order, amount=order.total_price, payment_method='RAZORPAY', payment_status='Pending')

        payment.payment_method = 'RAZORPAY'
        # store external order id if needed
        try:
            setattr(payment, 'external_order_id', rp_order.get('id'))
        except Exception:
            pass
        payment.save()

        return Response({'razorpay_order': rp_order, 'key_id': key_id, 'payment_id': payment.id})


class VerifyRazorpayPaymentView(APIView):
    """Verify Razorpay payment signature from frontend and mark payment completed."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Expect body: { payment_id, order_id, razorpay_order_id, razorpay_signature }
        payment_id = request.data.get('payment_id')
        razorpay_order_id = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature')

        if not (razorpay_order_id and razorpay_payment_id and razorpay_signature and payment_id):
            return Response({'error': 'Missing parameters.'}, status=400)

        from django.conf import settings
        # If Razorpay keys or SDK are missing, accept the payment as successful for local testing
        key_id = getattr(settings, 'RAZORPAY_KEY_ID', '')
        key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '')
        if key_id and key_secret:
            try:
                import razorpay
                client = razorpay.Client(auth=(key_id, key_secret))
                params_dict = {
                    'razorpay_order_id': razorpay_order_id,
                    'razorpay_payment_id': razorpay_payment_id,
                    'razorpay_signature': razorpay_signature
                }
                try:
                    client.utility.verify_payment_signature(params_dict)
                except Exception as e:
                    return Response({'error': 'Signature verification failed: ' + str(e)}, status=400)
            except Exception:
                # SDK import failed, fall through to mock-success below
                pass
        else:
            # No keys configured — treat as mock success
            pass

        # Find our Payment and mark completed
        try:
            from .models import Payment
            payment = Payment.objects.get(id=payment_id)
            payment.payment_status = 'Completed'
            from django.utils import timezone
            payment.paid_at = timezone.now()
            payment.save()
            return Response({'message': 'Payment verified and recorded.'})
        except Exception as e:
            return Response({'error': 'Payment record not found or update failed: ' + str(e)}, status=500)


class RestaurantListView(APIView):
    """Public list of restaurants for frontend browsing."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        restaurants = Restaurant.objects.filter(is_active=True).order_by('-created_at')
        serializer = RestaurantSerializer(restaurants, many=True)
        return Response(serializer.data)


class PopulateDemoMenuView(APIView):
    """Staff-only: populate demo menu items for all restaurants."""
    permission_classes = [IsAdminUser]

    def post(self, request):
        sample_items = [
            {"name": "Veg Biryani", "description": "Aromatic rice with vegetables", "price": 120, "is_available": True},
            {"name": "Paneer Butter Masala", "description": "Paneer in creamy tomato gravy", "price": 150, "is_available": True},
            {"name": "Chicken Curry", "description": "Spicy chicken curry", "price": 180, "is_available": True},
            {"name": "Tandoori Roti", "description": "Whole wheat flatbread", "price": 20, "is_available": True},
            {"name": "Butter Naan", "description": "Soft naan with butter", "price": 30, "is_available": True},
            {"name": "Gulab Jamun", "description": "Sweet dessert balls", "price": 50, "is_available": True},
            {"name": "Masala Dosa", "description": "Crispy dosa with potato filling", "price": 80, "is_available": True},
            {"name": "Idli Sambar", "description": "Steamed rice cakes with sambar", "price": 60, "is_available": True},
            {"name": "Egg Fried Rice", "description": "Fried rice with egg", "price": 110, "is_available": True},
            {"name": "Chilli Paneer", "description": "Spicy paneer starter", "price": 140, "is_available": True},
        ]

        created = 0
        for restaurant in Restaurant.objects.all():
            for item in sample_items:
                obj, was_created = MenuItem.objects.get_or_create(restaurant=restaurant, name=item['name'], defaults=item)
                if was_created:
                    created += 1

        return Response({'message': f'Added {created} menu items.'})


class PopulateDemoRestaurantsView(APIView):
    """Staff-only: create sample restaurants and demo menu items for testing/orderable kitchens."""
    permission_classes = [IsAdminUser]

    def post(self, request):
        sample_restaurants = [
            {"name": "Amma's Vantillu", "address": "Local Street, City", "phone": "9999999999", "description": "Homestyle Telugu kitchen"},
            {"name": "Andhra Ruchulu", "address": "Market Road, City", "phone": "8888888888", "description": "Andhra specialties"},
            {"name": "Pesarattu Palace", "address": "MG Road, City", "phone": "7777777777", "description": "Breakfast & tiffin"},
            {"name": "Dadi's Rasoi", "address": "Old Town, City", "phone": "6666666666", "description": "Home style curries"},
        ]

        created_restaurants = 0
        created_items = 0
        for r in sample_restaurants:
            obj, was_created = Restaurant.objects.get_or_create(name=r['name'], defaults={k: v for k, v in r.items() if k != 'name'})
            if was_created:
                created_restaurants += 1

            # add demo menu items for this restaurant
            demo_items = [
                {"name": "Veg Biryani", "description": "Aromatic rice with vegetables", "price": 120, "is_available": True},
                {"name": "Paneer Butter Masala", "description": "Paneer in creamy tomato gravy", "price": 150, "is_available": True},
                {"name": "Masala Dosa", "description": "Crispy dosa with potato filling", "price": 80, "is_available": True},
                {"name": "Tandoori Roti", "description": "Whole wheat flatbread", "price": 20, "is_available": True},
            ]
            for it in demo_items:
                mi, was_created_item = MenuItem.objects.get_or_create(restaurant=obj, name=it['name'], defaults={k: v for k, v in it.items()})
                if was_created_item:
                    created_items += 1

        return Response({'created_restaurants': created_restaurants, 'created_menu_items': created_items})
