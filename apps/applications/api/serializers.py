from rest_framework import serializers
from apps.applications.models import OnlineApplication
from apps.kindergartens.api.serializers import KindergartenSerializer


class OnlineApplicationSerializer(serializers.ModelSerializer):
    """
    Serializer for OnlineApplication model.
    """
    kindergarten = KindergartenSerializer(read_only=True)
    child_age = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = OnlineApplication
        fields = [
            'id', 'kindergarten', 'applicant_fio', 'applicant_relation_type',
            'child_fio', 'child_gender', 'child_dob', 'contact_phone',
            'application_date', 'is_read', 'child_age'
        ]
        read_only_fields = ['application_date', 'child_age']
    
    def get_child_age(self, obj):
        """
        Get child's age at the time of application.
        """
        return obj.get_child_age()


class OnlineApplicationCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating OnlineApplication.
    """
    class Meta:
        model = OnlineApplication
        fields = [
            'id', 'kindergarten', 'applicant_fio', 'applicant_relation_type',
            'child_fio', 'child_gender', 'child_dob', 'contact_phone'
        ]
    
    def validate_child_dob(self, value):
        """
        Validate child's age for application.
        """
        from datetime import date
        today = date.today()
        age = today.year - value.year - (
            (today.month, today.day) < (value.month, value.day)
        )
        
        if age < 1 or age > 8:
            raise serializers.ValidationError(
                'Возраст ребенка для заявки должен быть от 1 до 8 лет'
            )
        
        return value