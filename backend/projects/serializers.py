from rest_framework import serializers
from .models import Project, StageLock, CommitReflection


class StageLockSerializer(serializers.ModelSerializer):
    class Meta:
        model = StageLock
        fields = ['id', 'stage_id', 'stage_name', 'stage_index', 'locked_at', 'notes', 'is_locked']


class CommitReflectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommitReflection
        fields = ['id', 'stage_id', 'stage_name', 'started_at', 'completed_at', 'reflection_notes', 'committed']


class ProjectSerializer(serializers.ModelSerializer):
    current_stage = serializers.SerializerMethodField()
    progress_percentage = serializers.SerializerMethodField()
    total_stages = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = [
            'id', 'title', 'description', 'project_type', 'status',
            'current_stage_index', 'current_stage', 'progress_percentage',
            'total_stages', 'created_at', 'updated_at', 'completed_at',
        ]
        read_only_fields = ['created_at', 'updated_at', 'completed_at']
    
    def get_current_stage(self, obj):
        return obj.current_stage
    
    def get_progress_percentage(self, obj):
        return obj.progress_percentage
    
    def get_total_stages(self, obj):
        return len(obj.micro_stages)


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['title', 'description', 'project_type']
