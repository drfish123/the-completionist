from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

from .models import Project, StageLock, CommitReflection
from .serializers import (
    ProjectSerializer, 
    ProjectCreateSerializer,
    StageLockSerializer,
    CommitReflectionSerializer
)


class ProjectViewSet(viewsets.ModelViewSet):
    """CRUD operations for projects."""
    serializer_class = ProjectSerializer
    
    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProjectCreateSerializer
        return ProjectSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def start_reflection(self, request, pk=None):
        """Start the 60-second reflection period before locking a stage."""
        project = self.get_object()
        
        if project.status != 'active':
            return Response(
                {'error': 'Can only commit stages on active projects'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        current_stage = project.current_stage
        if not current_stage:
            return Response(
                {'error': 'No current stage found'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if already locked
        if StageLock.objects.filter(project=project, stage_id=current_stage['id'], unlocked_at__isnull=True).exists():
            return Response(
                {'error': 'This stage is already locked'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create reflection period
        reflection = CommitReflection.objects.create(
            project=project,
            stage_id=current_stage['id'],
            stage_name=current_stage['name'],
        )
        
        return Response({
            'reflection_id': reflection.id,
            'stage_name': current_stage['name'],
            'reflection_seconds': settings.COMMIT_REFLECTION_SECONDS,
            'started_at': reflection.started_at,
        })
    
    @action(detail=True, methods=['post'])
    def commit_stage(self, request, pk=None):
        """Complete the reflection and lock the stage."""
        project = self.get_object()
        reflection_id = request.data.get('reflection_id')
        notes = request.data.get('notes', '')
        
        try:
            reflection = CommitReflection.objects.get(
                id=reflection_id,
                project=project,
                completed_at__isnull=True
            )
        except CommitReflection.DoesNotExist:
            return Response(
                {'error': 'Reflection not found or already completed'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check minimum reflection time
        min_duration = timedelta(seconds=settings.COMMIT_REFLECTION_SECONDS)
        elapsed = timezone.now() - reflection.started_at
        
        if elapsed < min_duration:
            remaining = (min_duration - elapsed).total_seconds()
            return Response({
                'error': f'Reflection period not complete. {int(remaining)} seconds remaining.',
                'remaining_seconds': int(remaining),
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Complete the reflection
        reflection.completed_at = timezone.now()
        reflection.reflection_notes = notes
        reflection.committed = True
        reflection.save()
        
        # Create the stage lock
        current_stage = project.current_stage
        lock = StageLock.objects.create(
            project=project,
            stage_id=current_stage['id'],
            stage_name=current_stage['name'],
            stage_index=project.current_stage_index,
            notes=notes,
        )
        
        # Advance to next stage
        if not project.is_final_stage:
            project.current_stage_index += 1
            project.save()
        else:
            # Project complete!
            project.status = 'completed'
            project.completed_at = timezone.now()
            project.save()
        
        return Response({
            'message': f'Stage "{current_stage["name"]}" locked successfully!',
            'next_stage': project.current_stage,
            'progress': project.progress_percentage,
            'is_complete': project.status == 'completed',
        })
    
    @action(detail=True, methods=['post'])
    def abandon_reflection(self, request, pk=None):
        """Abandon the reflection (perfectionist escape valve)."""
        project = self.get_object()
        reflection_id = request.data.get('reflection_id')
        
        try:
            reflection = CommitReflection.objects.get(
                id=reflection_id,
                project=project,
                completed_at__isnull=True
            )
        except CommitReflection.DoesNotExist:
            return Response(
                {'error': 'Reflection not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        reflection.completed_at = timezone.now()
        reflection.committed = False
        reflection.save()
        
        return Response({
            'message': 'Reflection abandoned. Take your time and come back when ready.',
        })
    
    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        """Get the 'Zen Dashboard' data for a project."""
        project = self.get_object()
        
        return Response({
            'project': ProjectSerializer(project).data,
            'current_stage': project.current_stage,
            'next_stage': project.micro_stages[project.current_stage_index + 1] if not project.is_final_stage else None,
            'progress': project.progress_percentage,
            'locked_stages': StageLockSerializer(
                project.stage_locks.filter(unlocked_at__isnull=True),
                many=True
            ).data,
        })


class ProjectTemplateViewSet(viewsets.ViewSet):
    """View available project templates."""
    
    def list(self, request):
        templates = []
        for key, stages in settings.MICRO_STAGES.items():
            templates.append({
                'id': key,
                'name': key.replace('_', ' ').title(),
                'stages': stages,
                'stage_count': len(stages),
            })
        return Response(templates)
