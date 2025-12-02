from rest_framework import serializers
from apps.attendance.models import Attendance
from apps.kindergartens.api.serializers import ChildSerializer


class AttendanceSerializer(serializers.ModelSerializer):
    """
    Serializer for Attendance model.
    """
    child = ChildSerializer(read_only=True)
    child_name = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'child', 'child_name', 'date', 'status', 
            'reason', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_child_name(self, obj):
        """
        Get child's name.
        """
        return obj.child.fio if obj.child else None


class AttendanceCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating Attendance records.
    """
    class Meta:
        model = Attendance
        fields = ['id', 'child', 'date', 'status', 'reason']
    
    def validate_date(self, value):
        """
        Validate that date is not in the future.
        """
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError(
                'Дата посещаемости не может быть в будущем'
            )
        return value
    
    def validate(self, attrs):
        """
        Validate status-specific requirements.
        """
        status = attrs.get('status')
        reason = attrs.get('reason')
        
        if status == 'ABSENT' and not reason:
            raise serializers.ValidationError({
                'reason': 'Причина обязательна при отсутствии'
            })
        
        return attrs