from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import DeliveryPartner, Order

@shared_task
def broadcast_partner_location(partner_id):
    try:
        partner = DeliveryPartner.objects.get(id=partner_id)
        channel_layer = get_channel_layer()
        orders = Order.objects.filter(delivery_partner=partner)
        payload = {
            'order_updates': [],
            'partner': {
                'id': partner.id,
                'latitude': float(partner.latitude) if partner.latitude is not None else None,
                'longitude': float(partner.longitude) if partner.longitude is not None else None,
                'last_location_update': partner.last_location_update.isoformat() if partner.last_location_update else None,
            }
        }
        for o in orders:
            group = f'order_{o.id}'
            async_to_sync(channel_layer.group_send)(group, {'type': 'order.update', 'data': payload})
    except Exception:
        pass
