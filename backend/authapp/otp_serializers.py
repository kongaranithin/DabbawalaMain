from rest_framework import serializers
from django.contrib.auth.models import User
from .models import OTP

class OTPVerifySerializer(serializers.Serializer):
    username = serializers.CharField()
    otp_code = serializers.CharField(max_length=6)

    def validate(self, data):
        try:
            user = User.objects.get(username=data['username'])
            otp_obj = OTP.objects.get(user=user)
        except (User.DoesNotExist, OTP.DoesNotExist):
            raise serializers.ValidationError('Invalid user or OTP.')
        if otp_obj.otp_code != data['otp_code']:
            raise serializers.ValidationError('Incorrect OTP.')
        return data
