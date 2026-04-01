import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()
from authapp.models import Restaurant, MenuItem

PLACEHOLDER_REST = 'https://images.unsplash.com/photo-1600891964599-f61ba0e24092?w=800&auto=format&fit=crop'
PLACEHOLDER_ITEM = 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800&auto=format&fit=crop'

for r in Restaurant.objects.all():
    try:
        r.image = PLACEHOLDER_REST
    except Exception:
        pass
    r.save()

for m in MenuItem.objects.all():
    try:
        # set http(s) URL directly so frontend uses it
        m.image = PLACEHOLDER_ITEM
    except Exception:
        pass
    m.save()

print('Set placeholder images on restaurants and menu items.')
