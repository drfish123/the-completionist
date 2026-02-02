from django.contrib import admin
from .models import Project, StageLock, CommitReflection

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'project_type', 'status', 'progress_percentage', 'created_at']
    list_filter = ['status', 'project_type', 'created_at']
    search_fields = ['title', 'user__username']

@admin.register(StageLock)
class StageLockAdmin(admin.ModelAdmin):
    list_display = ['project', 'stage_name', 'locked_at', 'is_locked']
    list_filter = ['locked_at', 'unlocked_at']

@admin.register(CommitReflection)
class CommitReflectionAdmin(admin.ModelAdmin):
    list_display = ['project', 'stage_name', 'started_at', 'committed']
    list_filter = ['committed', 'started_at']
