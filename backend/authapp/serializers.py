from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Notification, Order, OrderItem, DeliveryPartner, CustomerProfile, Restaurant, MenuItem, Address

# Address Serializer
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'address_line', 'city', 'state', 'postal_code', 'is_default', 'latitude', 'longitude']
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Notification, Order, OrderItem, DeliveryPartner, CustomerProfile, Restaurant, MenuItem, Address

# Notification Serializer
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'user', 'message', 'is_read', 'created_at']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=True)
    phone = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )

        # Generate and send OTP
        from .models import OTP
        otp_obj, created = OTP.objects.get_or_create(user=user)
        otp_code = otp_obj.generate_otp()

        # Send OTP via email only
        from django.core.mail import send_mail
        from django.conf import settings
        try:
            send_mail(
                'Your OTP Code',
                f'Your OTP code is: {otp_code}',
                settings.EMAIL_HOST_USER,  # Use configured sender
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            # Optionally, log the error or handle as needed
            print(f"Failed to send OTP email: {e}")

        return user

# Order Item Serializer
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'menu_item', 'quantity', 'price']

# Order Serializer
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    pickup_address_display = serializers.SerializerMethodField()
    drop_address_display = serializers.SerializerMethodField()
    delivery_partner_info = serializers.SerializerMethodField()
    payment_status = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'customer', 'restaurant', 'delivery_partner', 'delivery_partner_info', 'pickup_address', 'pickup_address_display', 'drop_address', 'drop_address_display', 'total_price', 'status', 'ordered_at', 'delivered_at', 'delivery_code', 'payment_method', 'payment_status', 'items']

    def get_pickup_address_display(self, obj):
        if not obj.pickup_address:
            return None
        return f"{obj.pickup_address.address_line}, {obj.pickup_address.city}, {obj.pickup_address.state} {obj.pickup_address.postal_code}"

    def get_drop_address_display(self, obj):
        if not obj.drop_address:
            return None
        return f"{obj.drop_address.address_line}, {obj.drop_address.city}, {obj.drop_address.state} {obj.drop_address.postal_code}"

    def get_delivery_partner_info(self, obj):
        dp = obj.delivery_partner
        if not dp:
            return None
        return {
            'id': dp.id,
            'phone': dp.phone,
            'latitude': float(dp.latitude) if dp.latitude is not None else None,
            'longitude': float(dp.longitude) if dp.longitude is not None else None,
            'last_location_update': dp.last_location_update,
        }

    def get_payment_status(self, obj):
        try:
            p = obj.payment
            return p.payment_status
        except Exception:
            return None

# Create Order Serializer
class CreateOrderSerializer(serializers.ModelSerializer):
    # Make restaurant and items optional for pickup/delivery orders
    restaurant = serializers.PrimaryKeyRelatedField(queryset=Restaurant.objects.all(), required=False, allow_null=True)
    items = serializers.ListField(child=serializers.DictField(), write_only=True, required=False)
    pickup_address = serializers.PrimaryKeyRelatedField(queryset=Address.objects.all(), required=True)
    drop_address = serializers.PrimaryKeyRelatedField(queryset=Address.objects.all(), required=True)
    # optional payment_method (frontend may send it)
    payment_method = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Order
        fields = ['id', 'restaurant', 'pickup_address', 'drop_address', 'items', 'payment_method', 'status', 'delivery_code', 'ordered_at', 'total_price']
        read_only_fields = ['id', 'status', 'delivery_code', 'ordered_at', 'total_price']

    def create(self, validated_data):
        import random
        from .models import Payment

        user = self.context['request'].user
        # Ensure CustomerProfile exists for user (create if missing)
        customer, _ = CustomerProfile.objects.get_or_create(user=user, defaults={'phone': getattr(user, 'phone', '')})
        restaurant = validated_data.get('restaurant', None)
        pickup_address = validated_data['pickup_address']
        drop_address = validated_data['drop_address']
        payment_method = validated_data.pop('payment_method', 'COD')
        items_data = validated_data.pop('items', [])

        # Generate a unique 6-digit delivery code
        delivery_code = str(random.randint(100000, 999999))
        order = Order.objects.create(customer=customer, restaurant=restaurant, pickup_address=pickup_address, drop_address=drop_address, total_price=0, delivery_code=delivery_code, payment_method=payment_method)
        total = 0
        for item in items_data:
            try:
                menu_item = MenuItem.objects.get(id=item['menu_item'])
            except MenuItem.DoesNotExist:
                # If frontend sent a demo/fallback item (negative id or missing in DB), allow creating a temporary MenuItem
                name = item.get('name') or item.get('title')
                price_val = item.get('price')
                # Price may be a string like '179.00' — try to parse
                parsed_price = None
                try:
                    if price_val is not None:
                        parsed_price = float(price_val)
                except Exception:
                    parsed_price = None

                if name and parsed_price is not None:
                    # Ensure we have a restaurant to attach the demo menu item to
                    if not restaurant:
                        demo_restaurant, _ = Restaurant.objects.get_or_create(name='Demo Kitchen', defaults={'address': '', 'phone': '', 'description': 'Auto-created demo kitchen', 'is_active': False})
                        target_restaurant = demo_restaurant
                    else:
                        target_restaurant = restaurant
                    menu_item = MenuItem.objects.create(restaurant=target_restaurant, name=name[:100], description=item.get('description',''), price=parsed_price)
                else:
                    raise serializers.ValidationError({ 'items': f"Menu item with id {item.get('menu_item')} does not exist and no fallback data provided." })
            quantity = item.get('quantity', 1)
            try:
                price = float(menu_item.price) * int(quantity)
            except Exception:
                price = 0.0
            OrderItem.objects.create(order=order, menu_item=menu_item, quantity=quantity, price=price)
            total += price

        order.total_price = total
        order.save()

        # Create Payment object (track payment status)
        try:
            Payment.objects.create(order=order, amount=total, payment_method=payment_method, payment_status='Pending')
        except Exception:
            # If Payment model/creation fails, don't block order creation
            pass

        return order

# Delivery Partner Serializer
class DeliveryPartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryPartner
        fields = ['id', 'user', 'phone', 'vehicle_number', 'is_available', 'joined_at', 'latitude', 'longitude', 'last_location_update']

# Menu Item Serializer (used by restaurant_menu_view)
class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ['id', 'restaurant', 'name', 'description', 'price', 'is_available', 'image', 'created_at']


# Restaurant Serializer
class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'address', 'phone', 'description', 'is_active', 'created_at']
