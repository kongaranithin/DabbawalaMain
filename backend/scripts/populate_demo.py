import os
import sys
from pathlib import Path
# Ensure backend package is on PYTHONPATH so 'core.settings' resolves to backend/core/settings.py
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()
from django.contrib.auth.models import User
from authapp.models import Restaurant, MenuItem

print('Creating demo restaurants and menu items...')

owner = User.objects.filter(is_superuser=True).first()
if not owner:
    owner = User.objects.create(username='demo_owner')

created = 0
if Restaurant.objects.count() == 0:
    r1 = Restaurant.objects.create(name='Amma\'s Vantillu Hotel', address='Street 1, City', phone='9000000001', owner=owner)
    r2 = Restaurant.objects.create(name='Spice Andhra', address='Street 2, City', phone='9000000002', owner=owner)
    r3 = Restaurant.objects.create(name='Tiffin Point', address='Street 3, City', phone='9000000003', owner=owner)
    MenuItem.objects.create(restaurant=r1, name='Veg Thali', description='Homestyle assorted veg thali', price='179.00', is_available=True)
    MenuItem.objects.create(restaurant=r1, name='Chicken Roast', description='Spiced chicken roast', price='219.00', is_available=True)
    MenuItem.objects.create(restaurant=r2, name='Andhra Chicken Biryani', description='Hot biryani', price='220.00', is_available=True)
    MenuItem.objects.create(restaurant=r3, name='Idli Sambar', description='Soft idli with sambar', price='50.00', is_available=True)
    created = 4
else:
    print('Restaurants already exist, skipping creation.')

print('Done. Created menu items:', created)
