from django.core.management.base import BaseCommand
from authapp.models import Restaurant, MenuItem

class Command(BaseCommand):
    help = 'Add 10 generic menu items to every restaurant for demo ordering.'

    def handle(self, *args, **options):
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
        count = 0
        for restaurant in Restaurant.objects.all():
            for item in sample_items:
                obj, created = MenuItem.objects.get_or_create(restaurant=restaurant, name=item["name"], defaults=item)
                if created:
                    count += 1
        self.stdout.write(self.style.SUCCESS(f"Added {count} menu items to all restaurants."))
