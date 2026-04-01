from django.core.management.base import BaseCommand
from authapp.models import Restaurant, MenuItem

class Command(BaseCommand):
    help = 'Add 10 menu items with images to every restaurant.'

    def handle(self, *args, **options):
        # You must place your images in MEDIA_ROOT/menu_images/ and use the correct filenames below
        sample_items = [
            {"name": "Veg Biryani", "description": "Aromatic rice with vegetables", "price": 120, "is_available": True, "image": "menu_images/veg_biryani.jpg"},
            {"name": "Paneer Butter Masala", "description": "Paneer in creamy tomato gravy", "price": 150, "is_available": True, "image": "menu_images/paneer_butter_masala.jpg"},
            {"name": "Chicken Curry", "description": "Spicy chicken curry", "price": 180, "is_available": True, "image": "menu_images/chicken_curry.jpg"},
            {"name": "Tandoori Roti", "description": "Whole wheat flatbread", "price": 20, "is_available": True, "image": "menu_images/tandoori_roti.jpg"},
            {"name": "Butter Naan", "description": "Soft naan with butter", "price": 30, "is_available": True, "image": "menu_images/butter_naan.jpg"},
            {"name": "Gulab Jamun", "description": "Sweet dessert balls", "price": 50, "is_available": True, "image": "menu_images/gulab_jamun.jpg"},
            {"name": "Masala Dosa", "description": "Crispy dosa with potato filling", "price": 80, "is_available": True, "image": "menu_images/masala_dosa.jpg"},
            {"name": "Idli Sambar", "description": "Steamed rice cakes with sambar", "price": 60, "is_available": True, "image": "menu_images/idli_sambar.jpg"},
            {"name": "Egg Fried Rice", "description": "Fried rice with egg", "price": 110, "is_available": True, "image": "menu_images/egg_fried_rice.jpg"},
            {"name": "Chilli Paneer", "description": "Spicy paneer starter", "price": 140, "is_available": True, "image": "menu_images/chilli_paneer.jpg"},
        ]
        count = 0
        for restaurant in Restaurant.objects.all():
            for item in sample_items:
                obj, created = MenuItem.objects.get_or_create(
                    restaurant=restaurant,
                    name=item["name"],
                    defaults={k: v for k, v in item.items() if k != "image"}
                )
                if created and item["image"]:
                    obj.image = item["image"]
                    obj.save()
                    count += 1
        self.stdout.write(self.style.SUCCESS(f"Added {count} menu items with images to all restaurants."))
