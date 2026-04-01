from django.db import models
from django.contrib.auth.models import User
import random

class OTP(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	otp_code = models.CharField(max_length=6)
	created_at = models.DateTimeField(auto_now_add=True)
	is_verified = models.BooleanField(default=False)

	def generate_otp(self):
		self.otp_code = str(random.randint(100000, 999999))
		self.save()
		return self.otp_code

# --- Food Delivery Core Models ---

class CustomerProfile(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	phone = models.CharField(max_length=15)
	address = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

class Restaurant(models.Model):
	name = models.CharField(max_length=100)
	owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
	address = models.TextField()
	phone = models.CharField(max_length=15)
	description = models.TextField(blank=True)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)

class MenuItem(models.Model):
	restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='menu_items')
	name = models.CharField(max_length=100)
	description = models.TextField(blank=True)
	price = models.DecimalField(max_digits=8, decimal_places=2)
	is_available = models.BooleanField(default=True)
	image = models.ImageField(upload_to='menu_images/', blank=True, null=True)
	created_at = models.DateTimeField(auto_now_add=True)

class Address(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	address_line = models.TextField()
	city = models.CharField(max_length=50)
	state = models.CharField(max_length=50)
	postal_code = models.CharField(max_length=10)
	is_default = models.BooleanField(default=False)
	# Optional geolocation for mapping and nearest partner calculation
	latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
	longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

class DeliveryPartner(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	phone = models.CharField(max_length=15)
	vehicle_number = models.CharField(max_length=20, blank=True)
	is_available = models.BooleanField(default=True)
	joined_at = models.DateTimeField(auto_now_add=True)
	# Real-time location fields
	latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
	longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
	last_location_update = models.DateTimeField(null=True, blank=True)

class Order(models.Model):
	customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE)
	restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, null=True, blank=True)
	delivery_partner = models.ForeignKey(DeliveryPartner, on_delete=models.SET_NULL, null=True, blank=True)
	pickup_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='pickup_orders')
	drop_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='drop_orders')
	total_price = models.DecimalField(max_digits=10, decimal_places=2)
	status = models.CharField(max_length=20, default='Pending')
	ordered_at = models.DateTimeField(auto_now_add=True)
	delivered_at = models.DateTimeField(null=True, blank=True)
	delivery_code = models.CharField(max_length=6, null=True, blank=True)
	payment_method = models.CharField(max_length=50, null=True, blank=True)

class OrderItem(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
	menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
	quantity = models.PositiveIntegerField(default=1)
	price = models.DecimalField(max_digits=8, decimal_places=2)

class Payment(models.Model):
	order = models.OneToOneField(Order, on_delete=models.CASCADE)
	amount = models.DecimalField(max_digits=10, decimal_places=2)
	payment_method = models.CharField(max_length=20)
	payment_status = models.CharField(max_length=20, default='Pending')
	paid_at = models.DateTimeField(null=True, blank=True)


class Review(models.Model):
	customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE)
	restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
	rating = models.PositiveSmallIntegerField()
	comment = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

# --- Additional Enhancement Models ---

class UserActivityLog(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	action = models.CharField(max_length=100)
	timestamp = models.DateTimeField(auto_now_add=True)
	details = models.TextField(blank=True)

class Notification(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	message = models.TextField()
	is_read = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)

class Wishlist(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, null=True, blank=True)
	menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, null=True, blank=True)
	added_at = models.DateTimeField(auto_now_add=True)

class Coupon(models.Model):
	code = models.CharField(max_length=20, unique=True)
	description = models.TextField(blank=True)
	discount_percent = models.PositiveIntegerField()
	valid_from = models.DateTimeField()
	valid_to = models.DateTimeField()
	is_active = models.BooleanField(default=True)

class SupportTicket(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	subject = models.CharField(max_length=200)
	message = models.TextField()
	status = models.CharField(max_length=20, default='Open')
	created_at = models.DateTimeField(auto_now_add=True)
	resolved_at = models.DateTimeField(null=True, blank=True)

class RestaurantCategory(models.Model):
	name = models.CharField(max_length=100)
	description = models.TextField(blank=True)

class MenuCategory(models.Model):
	name = models.CharField(max_length=100)
	description = models.TextField(blank=True)
	restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)

class DeliveryZone(models.Model):
	name = models.CharField(max_length=100)
	city = models.CharField(max_length=100)
	area = models.TextField()

class Referral(models.Model):
	referrer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referrals_made')
	referred = models.ForeignKey(User, on_delete=models.CASCADE, related_name='referrals_received')
	code = models.CharField(max_length=20)
	reward = models.DecimalField(max_digits=8, decimal_places=2, default=0)
	created_at = models.DateTimeField(auto_now_add=True)

class AppFeedback(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	rating = models.PositiveSmallIntegerField()
	comment = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
