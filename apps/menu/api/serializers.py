from rest_framework import serializers
from apps.menu.models import Menu, MenuDetail
from apps.kindergartens.api.serializers import GroupSerializer


class MenuDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for MenuDetail model.
    """
    class Meta:
        model = MenuDetail
        fields = ['id', 'meal_type', 'dish_names']


class MenuSerializer(serializers.ModelSerializer):
    """
    Serializer for Menu model.
    """
    details = MenuDetailSerializer(many=True, required=False)
    group = GroupSerializer(read_only=True)
    
    class Meta:
        model = Menu
        fields = [
            'id', 'kindergarten', 'group', 'menu_type', 
            'day_of_week', 'date', 'is_template', 'details',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def create(self, validated_data):
        """
        Create menu with details.
        """
        details_data = validated_data.pop('details', [])
        menu = Menu.objects.create(**validated_data)
        
        for detail_data in details_data:
            MenuDetail.objects.create(menu=menu, **detail_data)
        
        return menu
    
    def update(self, instance, validated_data):
        """
        Update menu with details.
        """
        details_data = validated_data.pop('details', [])
        details = instance.details.all()
        
        # Update menu fields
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
                MenuDetail.objects.create(menu=instance, **detail_data)
        
        # Delete extra details
        if len(details_data) < len(details):
            for detail in details[len(details_data):]:
                detail.delete()
        
        return instance


class MenuCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating Menu.
    """
    details = MenuDetailSerializer(many=True, required=False)
    
    class Meta:
        model = Menu
        fields = [
            'id', 'kindergarten', 'group', 'menu_type', 
            'day_of_week', 'date', 'is_template', 'details'
        ]
    
    def validate(self, attrs):
        """
        Validate menu type-specific requirements.
        """
        menu_type = attrs.get('menu_type')
        day_of_week = attrs.get('day_of_week')
        date = attrs.get('date')
        
        if menu_type == 'WEEKDAY':
            if date:
                raise serializers.ValidationError({
                    'date': 'Для типа "День недели" поле даты не должно быть заполнено'
                })
            if day_of_week is None:
                raise serializers.ValidationError({
                    'day_of_week': 'Для типа "День недели" необходимо указать день недели'
                })
        elif menu_type == 'DATE':
            if day_of_week:
                raise serializers.ValidationError({
                    'day_of_week': 'Для типа "Конкретная дата" поле дня недели не должно быть заполнено'
                })
            if date is None:
                raise serializers.ValidationError({
                    'date': 'Для типа "Конкретная дата" необходимо указать дату'
                })
        
        return attrs