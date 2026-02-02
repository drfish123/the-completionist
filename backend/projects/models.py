from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
import json

class Project(models.Model):
    """An artistic project broken into micro-stages."""
    
    PROJECT_TYPES = [
        ('illustration', 'Illustration'),
        ('character_design', 'Character Design'),
        ('concept_art', 'Concept Art'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
        ('abandoned', 'Abandoned'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    project_type = models.CharField(max_length=50, choices=PROJECT_TYPES, default='illustration')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Current progress
    current_stage_index = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    @property
    def micro_stages(self):
        """Get micro-stages configuration for this project type."""
        return settings.MICRO_STAGES.get(self.project_type, [])
    
    @property
    def current_stage(self):
        """Get the current micro-stage."""
        stages = self.micro_stages
        if self.current_stage_index < len(stages):
            return stages[self.current_stage_index]
        return None
    
    @property
    def progress_percentage(self):
        """Calculate completion percentage."""
        stages = self.micro_stages
        if not stages:
            return 0
        if self.status == 'completed':
            return 100
        return int((self.current_stage_index / len(stages)) * 100)
    
    @property
    def is_final_stage(self):
        """Check if we're on the last stage."""
        return self.current_stage_index >= len(self.micro_stages) - 1


class StageLock(models.Model):
    """Records when a stage was locked and prevents going back."""
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='stage_locks')
    stage_id = models.CharField(max_length=50)
    stage_name = models.CharField(max_length=100)
    stage_index = models.IntegerField()
    
    # Lock information
    locked_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, help_text="Reflection notes before locking")
    
    # Version tracking (for file uploads)
    file_hash = models.CharField(max_length=64, blank=True, help_text="Hash of the locked version")
    file_url = models.URLField(blank=True, help_text="URL to the locked version of the work")
    
    # Emergency unlock (for extreme cases)
    unlocked_at = models.DateTimeField(null=True, blank=True)
    unlock_reason = models.TextField(blank=True)
    
    class Meta:
        ordering = ['stage_index']
        unique_together = ['project', 'stage_id']
    
    def __str__(self):
        return f"{self.project.title} - {self.stage_name} (Locked)"
    
    @property
    def is_locked(self):
        return self.unlocked_at is None


class CommitReflection(models.Model):
    """The 60-second reflection period before locking a stage."""
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='reflections')
    stage_id = models.CharField(max_length=50)
    stage_name = models.CharField(max_length=100)
    
    # Reflection data
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    reflection_notes = models.TextField(blank=True)
    
    # Did they commit or chicken out?
    committed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        status = "Committed" if self.committed else "Abandoned"
        return f"{self.project.title} - {self.stage_name} Reflection ({status})"
