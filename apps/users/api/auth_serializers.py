from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from phonenumber_field.formfields import PhoneNumberField
from apps.users.models import CustomUser


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom serializer for token authentication using phone number.
    """
    phone_number = PhoneNumberField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, attrs):
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        # Normalize phone number
        phone_number = str(phone_number).replace(' ', '').replace('-', '')
        if not phone_number.startswith('+998'):
            if phone_number.startswith('998'):
                phone_number = '+' + phone_number
            elif phone_number.startswith('8'):
                phone_number = '+998' + phone_number[1:]
            else:
                phone_number = '+998' + phone_number
        
        # Authenticate user
        user = authenticate(
            phone_number=phone_number,
            password=password
        )
        
        if not user:
            raise serializers.ValidationError(
                'Неверный номер телефона или пароль'
            )
        
        if not user.is_active:
            raise serializers.ValidationError(
                'Аккаунт деактивирован'
            )
        
        # The default result (access/refresh tokens)
        data = super().validate(attrs)
        
        # Custom data
        data.update({
            'user': {
                'id': user.id,
                'phone_number': user.phone_number,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        })
        
        return data
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['phone_number'] = user.phone_number
        token['role'] = user.role
        token['is_active'] = user.is_active
        
        return token


class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for password change endpoint.
    """
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_new_password = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_new_password']:
            raise serializers.ValidationError({
                'confirm_new_password': 'Новые пароли не совпадают.'
            })
        
        return attrs


class PasswordResetSerializer(serializers.Serializer):
    """
    Serializer for password reset endpoint.
    """
    phone_number = PhoneNumberField(required=True)
    
    def validate_phone_number(self, value):
        """
        Validate that user with this phone number exists.
        """
        if not CustomUser.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError(
                'Пользователь с таким номером телефона не найден.'
            )
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Serializer for password reset confirmation.
    """
    phone_number = PhoneNumberField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_new_password = serializers.CharField(required=True)
    token = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_new_password']:
            raise serializers.ValidationError({
                'confirm_new_password': 'Новые пароли не совпадают.'
            })
        
        return attrs