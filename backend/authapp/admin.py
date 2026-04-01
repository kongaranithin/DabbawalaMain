from django.contrib import admin
from .models import (
	OTP, CustomerProfile, Restaurant, MenuItem, Order, OrderItem, DeliveryPartner, Address, Payment, Review
)

admin.site.register(OTP)
admin.site.register(CustomerProfile)
admin.site.register(Restaurant)
admin.site.register(MenuItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(DeliveryPartner)
admin.site.register(Address)
admin.site.register(Payment)
admin.site.register(Review)
