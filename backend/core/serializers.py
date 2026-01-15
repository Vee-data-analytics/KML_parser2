from rest_framework import serializers
from .models import KMLUpload, FieldArea, Duplicate, Participant


class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participant
        fields = ['id', 'name', 'role', 'email', 'created_at']


class KMLUploadSerializer(serializers.ModelSerializer):
    feature_count = serializers.IntegerField(
        source='features.count', read_only=True)

    class Meta:
        model = KMLUpload
        fields = [
            'id', 'file', 'file_name', 'uploaded_by_name',
            'project_name', 'region', 'uploaded_at',
            'status', 'error_message', 'feature_count'
        ]
        read_only_fields = ['uploaded_at', 'status', 'error_message']

    def validate_uploaded_by_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Uploaded by name cannot be empty.")
        return value.strip()

    def validate_project_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Project name cannot be empty.")
        return value.strip()


class FieldAreaSerializer(serializers.ModelSerializer):
    project = serializers.CharField(
        source='upload.project_name', read_only=True)
    uploader = serializers.CharField(
        source='upload.uploaded_by_name', read_only=True)

    class Meta:
        model = FieldArea
        fields = [
            'id', 'name', 'description', 'geom',
            'properties', 'project', 'uploader',
            'upload', 'created_at'
        ]


class DuplicateSerializer(serializers.ModelSerializer):
    original_name = serializers.CharField(
        source='existing_area.name', read_only=True)
    duplicate_name = serializers.CharField(
        source='new_area.name', read_only=True)

    class Meta:
        model = Duplicate
        fields = [
            'id', 'new_area', 'existing_area',
            'overlap_percentage', 'status', 'detected_at',
            'original_name', 'duplicate_name'
        ]
