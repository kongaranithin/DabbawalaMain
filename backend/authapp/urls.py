from django.urls import path

from .views import UserRegistrationView, OTPVerifyView, LoginView, NotificationListView, NotificationMarkReadView, OrderListCreateView, AssignDeliveryPartnerView, UpdateOrderStatusView, AddressListCreateView, OrderDetailView, AvailableOrdersView, AcceptOrderView, UpdatePartnerLocationView, GetOrderTrackingView, PopulateDemoMenuView, PopulateDemoRestaurantsView, CreateRazorpayOrderView, VerifyRazorpayPaymentView, RestaurantListView, ProcessPaymentView
from .verify_delivery_code_view import VerifyDeliveryCodeView
from .password_reset_views import PasswordResetRequestView, PasswordResetConfirmView
from .restaurant_menu_view import RestaurantMenuView

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('verify-otp/', OTPVerifyView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('notifications/', NotificationListView.as_view(), name='notifications-list'),
    path('notifications/<int:pk>/read/', NotificationMarkReadView.as_view(), name='notification-mark-read'),
    path('orders/', OrderListCreateView.as_view(), name='order-list-create'),
    path('orders/<int:order_id>/', OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:order_id>/assign/', AssignDeliveryPartnerView.as_view(), name='assign-delivery-partner'),
    path('delivery/orders/available/', AvailableOrdersView.as_view(), name='delivery-available-orders'),
    path('delivery/orders/<int:order_id>/accept/', AcceptOrderView.as_view(), name='delivery-accept-order'),
    path('delivery/partner/location/', UpdatePartnerLocationView.as_view(), name='delivery-partner-location'),
    path('orders/<int:order_id>/tracking/', GetOrderTrackingView.as_view(), name='order-tracking'),
    path('orders/<int:order_id>/status/', UpdateOrderStatusView.as_view(), name='update-order-status'),
    path('addresses/', AddressListCreateView.as_view(), name='address-list-create'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('orders/<int:order_id>/verify-delivery-code/', VerifyDeliveryCodeView.as_view(), name='verify-delivery-code'),
    path('restaurants/', RestaurantListView.as_view(), name='restaurants-list'),
    path('restaurants/<int:restaurant_id>/menu/', RestaurantMenuView.as_view(), name='restaurant-menu'),
    path('demo/populate-menu/', PopulateDemoMenuView.as_view(), name='populate-demo-menu'),
    path('demo/populate-restaurants/', PopulateDemoRestaurantsView.as_view(), name='populate-demo-restaurants'),
    path('payments/razorpay/create-order/', CreateRazorpayOrderView.as_view(), name='razorpay-create-order'),
    path('payments/razorpay/verify/', VerifyRazorpayPaymentView.as_view(), name='razorpay-verify'),
    path('payments/process/', ProcessPaymentView.as_view(), name='process-payment'),
]
