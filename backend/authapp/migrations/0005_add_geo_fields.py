from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('authapp', '0004_order_payment_method'),
    ]

    operations = [
        migrations.AddField(
            model_name='address',
            name='latitude',
            field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='address',
            name='longitude',
            field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='deliverypartner',
            name='latitude',
            field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='deliverypartner',
            name='longitude',
            field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='deliverypartner',
            name='last_location_update',
            field=models.DateTimeField(null=True, blank=True),
        ),
    ]
