from rest_framework import serializers
from apps.schedule.models import DailySchedule, ScheduleDetail
from apps.kindergartens.api.serializers import GroupSerializer


class ScheduleDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for ScheduleDetail model.
    """
    class Meta:
        model = ScheduleDetail
        fields = ['id', 'start_time', 'end_time', 'activity_name']


class DailyScheduleSerializer(serializers.ModelSerializer):
    """
    Serializer for DailySchedule model.
    """
    details = ScheduleDetailSerializer(many=True, required=False)
    group = GroupSerializer(read_only=True)
    
    class Meta:
        model = DailySchedule
        fields = [
            'id', 'kindergarten', 'group', 'schedule_type', 
            'day_of_week', 'date', 'is_template', 'details',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def create(self, validated_data):
        """
        Create schedule with details.
        """
        details_data = validated_data.pop('details', [])
        schedule = DailySchedule.objects.create(**validated_data)
        
        for detail_data in details_data:
            ScheduleDetail.objects.create(schedule=schedule, **detail_data)
        
        return schedule
    
    def update(self, instance, validated_data):
        """
        Update schedule with details.
        """
        details_data = validated_data.pop('details', [])
        details = instance.details.all()
        
        # Update schedule fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update details
        for i, detail_data in enumerate(details_data):
            if i < len(details):
                # Update existing detail
                detail = details[i]
                for attr, value in detail_data.items():
                    setattr(detail, attr, value)
                detail.save()
            else:
                # Create new detail
                ScheduleDetail.objects.create(schedule=instance, **detail_data)
        
        # Delete extra details
        if len(details_data) < len(details):
            for detail in details[len(details_data):]:
                detail.delete()
        
        return instance


class DailyScheduleCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating DailySchedule.
    """
    details = ScheduleDetailSerializer(many=True, required=False)
    
    class Meta:
        model = DailySchedule
        fields = [
            'id', 'kindergarten', 'group', 'schedule_type', 
            'day_of_week', 'date', 'is_template', 'details'
        ]
    
    def validate(self, attrs):
        """
        Validate schedule type-specific requirements.
        """
        schedule_type = attrs.get('schedule_type')
        day_of_week = attrs.get('day_of_week')
        date = attrs.get('date')
        
        if schedule_type == 'WEEKDAY':
            if date:
                raise serializers.ValidationError({
                    'date': 'Для типа "День недели" поле даты не должно быть заполнено'
                })
            if day_of_week is None:
                raise serializers.ValidationError({
                    'day_of_week': 'Для типа "День недели" необходимо указать день недели'
                })
        elif schedule_type == 'DATE':
            if day_of_week:
                raise serializers.ValidationError({
                    'day_of_week': 'Для типа "Конкретная дата" поле дня недели не должно быть заполнено'
                })
            if date is None:
                raise serializers.ValidationError({
                    'date': 'Для типа "Конкретная дата" необходимо указать дату'
                })
        
        return attrs