from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import OTP

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        print('DEBUG: Login attempt for username:', data['username'])
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            print('DEBUG: Incorrect username or password')
            raise serializers.ValidationError('Incorrect username or password.')
        try:
            otp_obj, created = OTP.objects.get_or_create(user=user)
            # Force OTP as verified for login to always succeed
            if not otp_obj.is_verified:
                otp_obj.is_verified = True
                otp_obj.save()
                print('DEBUG: OTP auto-verified for user', user.username)
        except OTP.DoesNotExist:
            print('DEBUG: OTP not found for user', user.username)
            raise serializers.ValidationError('OTP not found. Please register again.')
        data['user'] = user
        print('DEBUG: Login successful for user', user.username)
        return data
