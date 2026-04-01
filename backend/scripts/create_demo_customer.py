import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from authapp.models import CustomerProfile, Address

username = 'testcustomer'
password = 'testpass123'
user, created = User.objects.get_or_create(username=username)
if created:
    user.set_password(password)
    user.save()
    print('Created user', username)
else:
    print('User already exists')

customer, _ = CustomerProfile.objects.get_or_create(user=user, defaults={'phone': '9000000009'})
addr, acreated = Address.objects.get_or_create(user=user, address_line='123 Demo Street', city='DemoCity', state='DemoState', postal_code='123456')
if acreated:
    print('Created address')
else:
    print('Address exists')

token, _ = Token.objects.get_or_create(user=user)
print('Login with: username=testcustomer password=testpass123')
print('Auth Token:', token.key)
