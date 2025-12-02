from rest_framework import serializers
from apps.kindergartens.models import Kindergarten, Group, Child, ParentProfile, ChildParent
from apps.users.api.serializers import UserSerializer


class KindergartenSerializer(serializers.ModelSerializer):
    """
    Serializer for Kindergarten model.
    """
    director_name = serializers.SerializerMethodField(read_only=True)
    is_license_valid = serializers.SerializerMethodField(read_only=True)
    children_count = serializers.SerializerMethodField(read_only=True)
    groups_count = serializers.SerializerMethodField(read_only=True)
    director = UserSerializer(read_only=True)
    
    class Meta:
        model = Kindergarten
        fields = [
            'id', 'name', 'type', 'license_number', 'license_expiry_date',
            'region', 'city', 'district', 'street', 'house', 'landmark',
            'location', 'working_hours', 'meals_count', 'teaching_languages',
            'extra_circles', 'comment', 'is_active', 'director',
            'director_name', 'is_license_valid', 'children_count', 'groups_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_director_name(self, obj):
        """
        Get director's full name.
        """
        if obj.director:
            return f"{obj.director.first_name} {obj.director.last_name}"
        return None
    
    def get_is_license_valid(self, obj):
        """
        Check if license is valid.
        """
        return obj.is_license_valid()
    
    def get_children_count(self, obj):
        """
        Get total children count.
        """
        return obj.get_children_count()
    
    def get_groups_count(self, obj):
        """
        Get total groups count.
        """
        return obj.groups.count()


class GroupSerializer(serializers.ModelSerializer):
    """
    Serializer for Group model.
    """
    educator_name = serializers.SerializerMethodField(read_only=True)
    children_count = serializers.SerializerMethodField(read_only=True)
    educator = UserSerializer(read_only=True)
    
    class Meta:
        model = Group
        fields = [
            'id', 'name', 'kindergarten', 'educator', 'educator_name',
            'children_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_educator_name(self, obj):
        """
        Get educator's full name.
        """
        if obj.educator:
            return f"{obj.educator.first_name} {obj.educator.last_name}"
        return None
    
    def get_children_count(self, obj):
        """
        Get children count in the group.
        """
        return obj.get_children_count()


class ChildSerializer(serializers.ModelSerializer):
    """
    Serializer for Child model.
    """
    group_name = serializers.SerializerMethodField(read_only=True)
    age = serializers.SerializerMethodField(read_only=True)
    parents = UserSerializer(many=True, read_only=True)
    
    class Meta:
        model = Child
        fields = [
            'id', 'fio', 'gender', 'dob', 'group', 'group_name',
            'parents', 'age', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'age']
    
    def get_group_name(self, obj):
        """
        Get group name.
        """
        if obj.group:
            return obj.group.name
        return None
    
    def get_age(self, obj):
        """
        Get child's age.
        """
        return obj.get_age()


class ChildParentSerializer(serializers.ModelSerializer):
    """
    Serializer for ChildParent model.
    """
    child = ChildSerializer(read_only=True)
    parent = UserSerializer(read_only=True)
    
    class Meta:
        model = ChildParent
        fields = ['id', 'child', 'parent', 'relation_type', 'created_at']
        read_only_fields = ['created_at']