import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()
from django.contrib.auth.models import User
from authapp.models import Restaurant, MenuItem, Address, CustomerProfile

print('Creating 6 demo restaurants, each with 6 items...')
owner = User.objects.filter(is_superuser=True).first()
if not owner:
    owner = User.objects.create(username='demo_owner_big')

rest_data = [
    ("Amma's Vantillu Hotel", 'House-style telugu food'),
    ("Spice Andhra", 'Andhra spicy delights'),
    ("Tiffin Point", 'Tiffin and snacks'),
    ("Royal Biryani", 'Biryani varieties'),
    ("Green Vegan Cafe", 'Vegan bowls and salads'),
    ("Coastal Flavours", 'Seafood and coastal dishes'),
]

created_restaurants = []
for i, (rname, desc) in enumerate(rest_data, start=1):
    r, created = Restaurant.objects.get_or_create(name=rname, defaults={'address': f'{i} Demo St, City', 'phone': f'90000000{10+i}', 'owner': owner, 'description': desc})
    created_restaurants.append(r)

# Items template per restaurant
items_template = [
    ('Veg Thali', 'Homestyle assorted veg thali', '120.00'),
    ('Chicken Roast', 'Spiced chicken roast', '219.00'),
    ('Paneer Butter Masala', 'Creamy paneer curry', '150.00'),
    ('Masala Dosa', 'Crispy dosa with potato filling', '80.00'),
    ('Gutti Vankaya Curry', 'Stuffed brinjal curry', '160.00'),
    ('Jeera Rice', 'Fragrant cumin rice', '60.00'),
]

total_items = 0
for r in created_restaurants:
    # remove existing items to ensure a clean set
    MenuItem.objects.filter(restaurant=r).delete()
    for name, desc, price in items_template:
        MenuItem.objects.create(restaurant=r, name=f"{r.name} — {name}", description=desc, price=price, is_available=True)
        total_items += 1

print(f'Created {len(created_restaurants)} restaurants with {total_items} items total.')

# Ensure demo customer exists and has 2 addresses
username = 'testcustomer'
password = 'testpass123'
user, created = User.objects.get_or_create(username=username)
if created:
    user.set_password(password)
    user.save()

customer, _ = CustomerProfile.objects.get_or_create(user=user, defaults={'phone': '9000000009'})
A1, a1c = Address.objects.get_or_create(user=user, address_line='123 Demo Street', city='DemoCity', state='DemoState', postal_code='123456')
A2, a2c = Address.objects.get_or_create(user=user, address_line='456 Another Rd', city='DemoCity', state='DemoState', postal_code='654321')
print('Demo customer and addresses ready.')

# Print token if authtoken available
try:
    from rest_framework.authtoken.models import Token
    token, _ = Token.objects.get_or_create(user=user)
    print('Auth token for testcustomer:', token.key)
except Exception:
    pass
