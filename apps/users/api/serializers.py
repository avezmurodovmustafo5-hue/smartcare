from rest_framework import serializers
from django.contrib.auth import get_user_model
from phonenumber_field.formfields import PhoneNumberField
from apps.users.models import CustomUser
from apps.kindergartens.models import ParentProfile


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for CustomUser model.
    """
    phone_number = PhoneNumberField()
    
    class Meta:
        model = User
        fields = [
            'id', 'phone_number', 'first_name', 'last_name', 
            'role', 'is_active', 'date_joined', 'last_login'
        ]
        read_only_fields = ['date_joined', 'last_login']
    
    def validate_phone_number(self, value):
        """
        Validate phone number format and uniqueness.
        """
        # Normalize phone number
        value = str(value).replace(' ', '').replace('-', '')
        if not value.startswith('+998'):
            if value.startswith('998'):
                value = '+' + value
            elif value.startswith('8'):
                value = '+998' + value[1:]
            else:
                value = '+998' + value
        
        # Check uniqueness
        if User.objects.filter(phone_number=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError("Пользователь с таким номером телефона уже существует.")
        
        return value


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating users with password confirmation.
    """
    phone_number = PhoneNumberField()
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'phone_number', 'first_name', 'last_name', 
            'role', 'password', 'confirm_password'
        ]
    
    def validate(self, attrs):
        """
        Validate password confirmation.
        """
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Пароли не совпадают.'
            })
        return attrs
    
    def validate_phone_number(self, value):
        """
        Validate phone number format and uniqueness.
        """
        value = str(value).replace(' ', '').replace('-', '')
        if not value.startswith('+998'):
            if value.startswith('98'):
                value = '+' + value
            elif value.startswith('8'):
                value = '+998' + value[1:]
            else:
                value = '+998' + value
        
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Пользователь с таким номером телефона уже существует.")
        
        return value
    
    def create(self, validated_data):
        """
        Create user with hashed password.
        """
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        return user


class ParentProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for ParentProfile model.
    """
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ParentProfile
        fields = ['id', 'user', 'relation_type', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']