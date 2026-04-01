from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Restaurant, MenuItem
from .serializers import MenuItemSerializer

# Public menu view: allow unauthenticated GET for browsing menus, but restrict POST to staff users
class RestaurantMenuView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, restaurant_id):
        try:
            restaurant = Restaurant.objects.get(id=restaurant_id)
            menu_items = MenuItem.objects.filter(restaurant=restaurant, is_available=True)
            if not menu_items.exists():
                # Provide demo menu items when restaurant has no items in DB
                # Return demo items that are clearly non-persistent (negative ids)
                sample_items = [
                    {"id": -1000, "restaurant": restaurant.id, "name": "Veg Biryani", "description": "Aromatic rice with vegetables", "price": "120.00", "is_available": True, "image": "", "demo": True},
                    {"id": -1001, "restaurant": restaurant.id, "name": "Paneer Butter Masala", "description": "Paneer in creamy tomato gravy", "price": "150.00", "is_available": True, "image": "", "demo": True},
                    {"id": -1002, "restaurant": restaurant.id, "name": "Masala Dosa", "description": "Crispy dosa with potato filling", "price": "80.00", "is_available": True, "image": "", "demo": True},
                    {"id": -1003, "restaurant": restaurant.id, "name": "Tandoori Roti", "description": "Whole wheat flatbread", "price": "20.00", "is_available": True, "image": "", "demo": True},
                ]
                return Response(sample_items)
            serializer = MenuItemSerializer(menu_items, many=True)
            return Response(serializer.data)
        except Restaurant.DoesNotExist:
            return Response({'error': 'Restaurant not found.'}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request, restaurant_id):
        """
        Add a new menu item to a restaurant. Requires admin/staff permissions.
        Accepts: name, description, price, is_available, image (multipart/form-data)
        """
        try:
            restaurant = Restaurant.objects.get(id=restaurant_id)
        except Restaurant.DoesNotExist:
            return Response({'error': 'Restaurant not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Only staff users may add menu items
        if not request.user or not request.user.is_authenticated or not request.user.is_staff:
            return Response({'error': 'Only staff can add menu items.'}, status=status.HTTP_403_FORBIDDEN)

        data = request.data.copy()
        data['restaurant'] = restaurant.id
        serializer = MenuItemSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
